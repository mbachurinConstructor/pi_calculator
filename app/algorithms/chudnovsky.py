from typing import Callable, Optional, Tuple
import math 
import gmpy2 
from gmpy2 import mpz 

# macros 
C = 640320 
C3_OVER_24 = mpz(C ** 3 // 24)
A_CONST = mpz(13591409)
B_CONST = mpz(545140134) 
MULT_CONST = mpz(426880)
SQRT_C = mpz(10005)

_DIGITS_PER_TERM = 14.181647462725477

PI_REFERENCE = (
    "3."
    "14159265358979323846264338327950288419716939937510582097494459230781640628620899"
    "86280348253421170679821480865132823066470938446095505822317253594081284811174502"
    "84102701938521105559644622948954930381964428810975665933446128475648233786783165"
    "27120190914564856692346034861045432664821339360726024914127372458700660631558817"
    "48815209209628292540917153643678925903600113305305488204665213841469519415116094"
    "33057270365759591953092186117381932611793105118548074462379962749567351885752724"
    "89122793818301194912983367336244065664308602139494639522473719070217986094370277"
)

def terms_needed(n: int) -> int:
    if n <= 0:
        return 0
    return int(math.ceil(n/ _DIGITS_PER_TERM))

def binary_splitting(a: int, b: int) -> Tuple[mpz, mpz, mpz]:
    if b - a == 1:
        if a == 0:
            Pab = mpz(1)
            Qab = mpz(1)
        else:
            a_mp = mpz(a)
            Pab = mpz(((6 * a) - 5) * (2 * a - 1) * (6 * a - 1))
            Qab = a_mp ** 3 * C3_OVER_24
        Tab = Pab * (A_CONST + B_CONST * mpz(a))

        if a & 1:
            Tab = -Tab
        return Pab, Qab, Tab
    
    m = (a + b) // 2
    P1, Q1, T1 = binary_splitting(a,m)
    P2, Q2, T2 = binary_splitting(m, b)
    Pab = P1 * P2 
    Qab = Q1 * Q2 
    Tab = T1 * Q2 + P1 * T2
    return Pab, Qab, Tab 


def compute_pi(n: int,
    update_callback: Optional[Callable[[float, int], None]] = None,
    chunk_terms: int = 16
) -> str:
    if n < 0:
        raise ValueError("n must be non-negative")

    if n == 0:
        return "3"

    N = terms_needed(n)
    if N <= 0:
        return "3"

    P_total = mpz(1)
    Q_total = mpz(1)
    T_total = mpz(0)

    terms_done = 0

    for i in range(0, N, chunk_terms):
        end = min(N, i + chunk_terms)
        P_chunk, Q_chunk, T_chunk = binary_splitting(i, end)

        T_total = T_total * Q_chunk + P_total * T_chunk
        P_total = P_total * P_chunk
        Q_total = Q_total * Q_chunk

        terms_done = end
        if update_callback:
            progress = min(terms_done / float(N), 1.0)
            try:
                update_callback(progress, terms_done)
            except Exception:
                pass
    sqrtC = gmpy2.isqrt(SQRT_C * (mpz(10) ** (2 * n)))

    pi_integer = (Q_total * MULT_CONST * sqrtC) // T_total
    pi_str = str(pi_integer)
    return pi_str[0] + "." + pi_str[1:n+1]


def verify_pi(n: int,  computed_pi: str, tolerance_digits: int = 0) -> bool:
    ref_len = min(n + 2, len(PI_REFERENCE))
    ref = PI_REFERENCE[:ref_len]

    if tolerance_digits > 0:
        ref = ref[:-tolerance_digits]
        computed_pi = computed_pi[:len(ref)]
    match = computed_pi.startswith(ref)
    if not match:
        for i, (c1, c2) in enumerate(zip(computed_pi, ref)):
            if c1!= c2 :
                print(f"mismatch at position {i}: computed - {c1} expected - {c2}")
                break
    return match
