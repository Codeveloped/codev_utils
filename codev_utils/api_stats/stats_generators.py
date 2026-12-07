import datetime

import numpy
from django.utils import timezone
from djpwr.managers import get_manager
from django.utils.module_loading import import_string
from djpwr_app_settings import app_settings

from lib.periods import CustomPeriod


class NoAPICallsForDate(RuntimeError): pass

class MaxTaskDurationExceeded(RuntimeError): pass

class TaskTimeWindowExpired(RuntimeError): pass


def daterange(start_date, end_date, include_end_date=False):
    days = int((end_date - start_date).days)

    if include_end_date:
        days += 1

    for n in range(days):
        yield start_date + datetime.timedelta(n)


class StatsGenerator:
    api_call_model = None
    stat_date_setting = None
    max_task_duration_setting = None
    delete_date_setting = None
    task_actor_path = None

    stat_methods = []

    def __init__(self):
        self.started = None
        self.max_task_duration = app_settings[self.max_task_duration_setting]

    def run(self):
        self.started = timezone.now()

        try:
            yesterday = datetime.date.today() - datetime.timedelta(days=1)
            start_date = self.stat_date + datetime.timedelta(days=1)

            message_types = self.get_variants()

            for stats_date in daterange(start_date, yesterday, include_end_date=True):

                try:
                    start_id = self.id_for_date(stats_date, 'first')
                    end_id = self.id_for_date(stats_date, 'last')
                except NoAPICallsForDate:
                    self.stat_date = stats_date
                    continue

                for message_type in message_types:
                    base_queryset = self.get_base_queryset(
                        stats_date, start_id, end_id, message_type)

                    api_call_count = base_queryset.count()

                    if not api_call_count:
                        continue

                    for stat_method_name in self.stat_methods:
                        getattr(self, stat_method_name)(stats_date, message_type, base_queryset)

                self.stat_date = stats_date

                self.check_task_run_time()

            self.delete_api_calls()


        except MaxTaskDurationExceeded:
            self.reschedule_task()
            return
        except TaskTimeWindowExpired:
            return

    def get_variants(self):
        raise NotImplementedError

    @property
    def api_calls(self):
        return get_manager(self.api_call_model)

    def get_base_queryset(self, stat_date, start_id, end_id, message_type):
        return self.api_calls.filter(
            id__gte=start_id,
            id__lte=end_id,
            message_type=message_type,
        )

    # Rows deleted per batch. Lower this on memory-constrained hosts: each
    # batch briefly holds this many ids (+ Django's delete-collector state)
    # in memory. 1_000 costs roughly a few hundred KB of ids plus whatever
    # the collector needs for cascades; drop to 1_000-2_000 on tight boxes.
    delete_batch_size = 1_000

    def delete_api_calls(self):
        oldest_api_call = self.api_calls.order_by('id').first()

        if oldest_api_call is None:
            return

        deletion_start_date = oldest_api_call.created.date()

        stat_date_safe = self.stat_date - datetime.timedelta(days=7)

        deletion_end_date = datetime.date.today()
        deletion_end_date -= datetime.timedelta(days=app_settings[self.delete_date_setting])
        deletion_end_date = min(deletion_end_date, stat_date_safe)

        if deletion_start_date >= deletion_end_date:
            return

        for deletion_date in CustomPeriod(deletion_start_date, deletion_end_date):
            try:
                end_id = self.id_for_date(deletion_date, 'last')

                # Delete in small id-range batches: QuerySet.delete() loads every
                # matched row (and related objects) into memory before issuing the
                # DELETE, which can exhaust memory when millions of rows match.
                while True:
                    batch_ids = list(
                        self.api_calls.filter(id__lte=end_id)
                        .order_by('id')
                        .values_list('id', flat=True)[: self.delete_batch_size]
                    )
                    if not batch_ids:
                        break
                    self.api_calls.filter(id__in=batch_ids).delete()

            except NoAPICallsForDate:
                continue

            self.check_task_run_time()

    @property
    def stat_date(self):
        return app_settings[self.stat_date_setting]

    @stat_date.setter
    def stat_date(self, value):
        app_settings[self.stat_date_setting] = value

    def id_for_date(self, chosen_date, first_or_last):
        if first_or_last == 'first':
            ordering = 'created'
        elif first_or_last == 'last':
            ordering = '-created'
        else:
            raise ValueError('first_of_last should specify with ID you want: first or last')

        start_datetime = self.start_of_day(chosen_date)
        end_datetime = self.end_of_day(chosen_date)

        row = self.api_calls.values('created', 'id').filter(
            created__gte=start_datetime,
            created__lte=end_datetime,
        ).order_by(ordering).first()

        if row is None:
            raise NoAPICallsForDate()

        return row['id']

    def check_task_run_time(self):
        # if datetime.datetime.now().hour > 5:
        #     raise TaskTimeWindowExpired()

        elapsed = datetime.datetime.now() - self.started

        if elapsed.total_seconds() > self.max_task_duration:
            raise MaxTaskDurationExceeded()

    def reschedule_task(self):
        task_actor = import_string(self.task_actor_path)
        task_actor.send()

    def start_of_day(self, chosen_date):
        return timezone.make_aware(datetime.datetime(
            chosen_date.year, chosen_date.month, chosen_date.day,
            0, 0, 0
        ))

    def end_of_day(self, chosen_date):
        return timezone.make_aware(datetime.datetime(
            chosen_date.year, chosen_date.month, chosen_date.day,
            23, 59, 59, 999999
        ))

    def duration_percentiles(self, request_durations):
        request_durations = [float(d) for d in request_durations]

        return numpy.percentile(request_durations, [50, 95, 99])
