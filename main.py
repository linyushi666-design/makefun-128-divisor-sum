import sys
import random
from math import gcd, isqrt

# Deterministic Miller-Rabin bases for n < 2^64
_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def _small_primes(limit=1000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i, v in enumerate(sieve) if v]


_SMALL = _small_primes()



def is_prime(n):
    if n < 2:
        return False
    for p in _SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _BASES:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


_rng = random.Random(0xC0FFEE)


def _pollard_rho(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    while True:
        c = _rng.randrange(1, n)
        x = _rng.randrange(0, n)
        y = x
        d = 1
        # Brent's cycle detection
        r = 1
        q = 1
        m = 128
        while d == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and d == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                d = gcd(q, n)
                k += m
            r <<= 1
        if d == n:
            d = 1
            while d == 1:
                ys = (ys * ys + c) % n
                d = gcd(abs(x - ys), n)
            if d == n:
                continue
        return d


def _fermat_factor(n, limit=256):
            """Return a factor when n's factors are close, else None.
        
    A short Fermat search is nearly free compared with Pollard rho and
            immediately splits balanced semiprimes whose factors are near sqrt(n).
            """
    a = isqrt(n)
            if a * a < n:
                a += 1
    for _ in range(limit):
                b2 = a * a - n
                b = isqrt(b2)
                if b * b == b2 and a > b:
                    return a - b
                a += 1
            return None


def _factor(n, out):
    if n == 1:
        return
    if is_prime(n):
                out[n] = out.get(n, 0) + 1
        return
            d = _fermat_factor(n) or _pollard_rho(n)
            _factor(d, out)
            _factor(n // d, out)


_cache = {}


def divisor_sum(n):
    if n <= 0:
        return 0
    if n == 1:
        return 1
        hit = _cache.get(n)
        if hit is not None:
            return hit
        m = n
        fac = {}
        for p in _SMALL:
            if p * p > m:
                break
            if m % p == 0:
                e = 0
                while m % p == 0:
                    m //= p
                    e += 1
                fac[p] = e
            if m == 1:
                break
        if m > 1:
                    _factor(m, fac)
        total = 1
        for p, e in fac.items():
                    # (p^(e+1) - 1) / (p - 1)
                    total *= (pow(p, e + 1) - 1) // (p - 1)
                _cache[n] = total
        return total


def solve_bytes(data):
    parts = data.split()
    if not parts:
                return ""
    nums = [int(x) for x in parts]
            # Brief format: line 1 is N, followed by N integers. Robust fallback:
            # if the first value is not the count of the rest, every value is a query.
    if len(nums) >= 2 and nums[0] == len(nums) - 1:
                nums = nums[1:]
    return "\n".join(str(divisor_sum(abs(n))) for n in nums) + "\n"


def main():
    # Grader mode (brief): read /input/<id>.in, write /output/<id>.out.
    # Local mode: stdin -> stdout (also: main.py <in> <out>).
    import glob
    import os

    if len(sys.argv) >= 3:
        with open(sys.argv[1], "rb") as fh:
            result = solve_bytes(fh.read())
        with open(sys.argv[2], "w") as fh:
            fh.write(result)
        return
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    files = sorted(glob.glob(os.path.join(input_dir, "*.in")))
    if files:
                os.makedirs(output_dir, exist_ok=True)
                for path in files:
                    stem = os.path.splitext(os.path.basename(path))[0]
                    with open(path, "rb") as fh:
                result = solve_bytes(fh.read())
                    out_path = os.path.join(output_dir, stem + ".out")
                    with open(out_path, "w") as fh:
                fh.write(result)
                    os.chmod(out_path, 0o644)
        return
    sys.stdout.write(solve_bytes(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
