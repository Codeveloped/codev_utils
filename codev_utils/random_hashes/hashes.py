import secrets

# Base 53:  0-9, a-z, A-Z. Removed 019, gloq, and IO for readability
BASE_53 = "2345678abcdefhijkmnprstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ"

# 53^5 =  418 million
# 53^6 =   22 billion
# 53^7 =  1.2 trillion
# 53^8 =   62 trillion
# 53^9 =  3.3 quadrillion


# Base 34 0-9, a-z. Removed 1 and l for readability
# Use in situation where upper vs lowercase may be a problem
BASE_34 = '234567890abcdefghijkmnopqrstuvwxyz'

# 34^5  =  45 million
# 34^6  = 1.5 billion
# 34^7  =  52 billion
# 34^7  =  52 billion
# 34^8  = 1.7 trillion
# 34^9  =  60 trillion
# 34^12 = 2.3 quintillion


def random_hash(length=6, charset=BASE_53):
    return "".join(secrets.choice(charset) for i in range(length))
