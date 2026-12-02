import math
import random

LIMIT = 10_000
sieve = bytearray(b"\x01") * LIMIT
for i in range(3, int(LIMIT**0.5) + 1, 2):
    if sieve[i]:
        sieve[i*i : LIMIT : 2*i] = b"\x00" * ((LIMIT - 1 - i*i) // (2*i) + 1)
SMALL_PRIMES = [2] + [i for i in range(3, LIMIT, 2) if sieve[i]]

def is_prime(n, k=40):
    if n < 2:
        return False
    for p in SMALL_PRIMES[:1200]:
        if n == p:
            return True
        if n % p == 0:
            return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(k):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

# Build base primorial to ~2037 bits (231 odd primes: 3..1459)
base_ls = [p for p in SMALL_PRIMES if p >= 3]
prod = 4
idx = 0
while prod.bit_length() < 2046:
    prod *= base_ls[idx]
    idx += 1

idx -= 1
prod //= base_ls[idx]

# Swap one small prime (5) for l_last = 1741 so every factor stays <= 1741
found = False
for skip_idx in range(idx - 1, -1, -1):
    sub_prod = prod // base_ls[skip_idx]
    for l_last in base_ls[idx:280]:
        p = sub_prod * l_last - 1
        if p.bit_length() == 2046 and is_prime(p):
            ls = base_ls[:skip_idx] + base_ls[skip_idx+1:idx] + [l_last]
            found = True
            break
    if found:
        break

assert found, "No 2046-bit prime found in range!"

num_primes = len(ls)
limbs = 32
max_exp = math.ceil(((2 ** (1024 / num_primes)) - 1) / 2)

def to_limbs(val, n_limbs=32):
    return [(val >> (64 * i)) & ((1 << 64) - 1) for i in range(n_limbs)]

R = 1 << (64 * limbs)
r_sq_mod_p = (R * R) % p
inv_min_p_mod_r = pow(-p, -1, R)
p_minus_1_halves = (p - 1) // 2
four_sqrt_p = 4 * math.isqrt(p)

def to_str(list_obj):
    o = ""
    for x in range(0, len(list_obj), 8):
        row = ", ".join(f"{val:#018x}" for val in list_obj[x:x + 8])
        o += f"    {row},\n"
    return o

print(f"Found: {found}, l_last: {l_last}, p bits: {p.bit_length()}")
print(f"#define LIMBS {limbs}")
print(f"#define NUM_PRIMES {num_primes}")
print(f"#define MAX_EXPONENT {max_exp}\n")
print("primes =", ls)
print("\np limbs =\n" + to_str(to_limbs(p)))
print("\nr_squared_mod_p limbs =\n" + to_str(to_limbs(r_sq_mod_p)))
print("\ninv_min_p_mod_r (64-bit) =", hex(inv_min_p_mod_r & ((1 << 64) - 1)))
print("\np_minus_1_halves limbs =\n" + to_str(to_limbs(p_minus_1_halves)))
print("\nfour_sqrt_p limbs =\n" + to_str(to_limbs(four_sqrt_p)))

fp_1 = R % p
p_minus_2 = p - 2

print("\nfp_1 limbs =\n" + to_str(to_limbs(fp_1)))
print("\np_minus_2 limbs =\n" + to_str(to_limbs(p_minus_2)))
