import random
import string


def generate_promo_code(length=10):
    prefix = random.choice(string.ascii_uppercase) + random.choice(string.digits)
    characters = string.ascii_uppercase + string.digits
    suffix = ''.join(random.choice(characters) for i in range(length - 2))
    promo_code = prefix + suffix
    return promo_code
