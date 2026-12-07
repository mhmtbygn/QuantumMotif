# Verification report

tests: 179. passed: 179. failed: 0. skipped: 0. exact: 100. certified: 72. numerical: 7. seconds: 848.6.

Categories: A exact rational or integer arithmetic; B certified (exact root isolation and interval arithmetic); C numerical (60-digit floating point).

| Section | Result | Category | Passed | Test | Detail |
|---|---|---|---|---|---|
| definite regime | Thm 3.1(d) | A | True | zero coupling, H0=-I, z=0, V=0, a=b | c0=5, c1..c30 all zero |
| definite regime | Thm 3.1(d) | A | True | eventually zero with V != 0 (a in kernel direction) | c0=1, c_n=0 for 1<=n<=30 |
| definite regime | Thm 3.1(a) | A | True | zero eigenvalue weight enters c0 only (convention 0^0 = 1) | c0 = sum of all weights; c_n for n>=1 = sum over nonzero eigenvalues |
| definite regime | Thm 3.1(b),(d) | A | True | whole odd class vanishes, even class has one active root and no zero | beta(1)=0, K0=1 |
| definite regime | Thm 3.1(b) | A | True | sign-change bound attained (beta = 1, -6, 15) | even zeros [2, 4], odd zeros [] |
| definite regime | Thm 3.1(c) | A | True | location bound (c) for the same instance, evaluated exactly | (9/4)^m <= 21 forces m <= 3; zeros at m = 1, 2 |
| definite regime | Thm 3.1(b) | A | True | complex weights: bound uses the smaller sign-change count | Re has 2 changes, Im has 0; no zero |
| definite regime | Thm 3.1(e) | A | True | a = b: c_2m != 0 for all m >= 1 unless V R0 a = 0 (15 pencils) |  |
| definite regime | Thm 3.1 | A | True | 20 random definite pencils: classes have squarefree positive real minimal polynomials, zeros <= K_r - 1, eventual vanishing <=> c_1..c_D = 0 | 20/20 pencils, N = 120, largest zero count in a class = 0 |
| definite regime | Prop 3.2 | A | True | 10 rays of two-coupling definite pencils: ray recurrence squarefree with real roots | 10/10 |
| definite regime | Thm 3.3(a) | A | True | d = 1: constant array realised (H0=-1, z=0, V=1) |  |
| definite regime | Thm 3.3(b) | A | True | d = 1: constant times real exponential realised |  |
| definite regime | Thm 3.3(c) | A | True | multinomial x constant x exponential realised for d = 2 (no contradiction with Prop 3.4) |  |
| definite regime | Thm 3.3(c) proof | A | True | falling-factorial identity: sum multinom * n1 * x^n = k x1 (x1+x2)^(k-1) |  |
| definite regime | Thm 3.3(a) proof | A | True | Q(n) = n1, d = 2: generic ray generating function has a double pole |  |
| definite regime | Prop 3.4 | A | True | 2^a + 3^b = 5^c on 13^3 points | zeros [(1, 1, 1), (2, 0, 1), (4, 2, 2)] |
| definite regime | Example 3.5 | A | True | c_n = L_(n+3) - 6, no zero for n <= 400 |  |
| definite regime | Example 3.5 | A | True | c_n = 0 mod M solvable for every 2 <= M <= 500 |  |
| indefinite regime | Example 4.4 | A | True | Example 4.4: printed matrices reproduce Berstel's sequence for n <= 600 | zeros [0, 1, 4, 6, 13, 52] |
| indefinite regime | Example 4.4 | A | True | Example 4.4: amplitude equals -g^2/(4g^3-4g^2+2g-1) |  |
| indefinite regime | Example 4.4 | A | True | Example 4.4: probe energy lies inside the spectral hull |  |
| indefinite regime | Thm 4.1 | A | True | Theorem 4.1 realisation of Berstel's sequence (dimension 3) |  |
| indefinite regime | Thm 4.1 | A | True | Theorem 4.1 on 8 random rational recurrences of order 2 to 5 |  |
| indefinite regime | Thm 4.2 | A | True | Theorem 4.2: explicit dilation reproduces 5 recurrences for n < 150, always indefinite | order, input bits, output bits: 3, 3, 3; 3, 6, 6; 5, 6, 6; 8, 6, 5; 12, 6, 6 |
| indefinite regime | Lemma 4.5 | A | True | Lemma 4.5: word sums equal n1^2 - 2 n2^2 - 1 on 25 x 20 points |  |
| indefinite regime | Thm 4.6 | A | True | Theorem 4.6: 36-level real symmetric pencil, F(n) = n1^2 - 2 n2^2 - 1 on 60 x 45 points | zeros [(1, 0), (3, 2), (17, 12)]; dimension 36 |
| indefinite regime | Thm 4.6 | A | True | Theorem 4.6 on six random polynomials in two and three variables |  |
| indefinite regime | Thm 4.7 | A | True | Fixed pencil: H0, V1, V2, z, a identical for k = 2,3,5,6,7; only b changes; F = Q_k |  |
| indefinite regime | Thm 4.7 | A | True | Real case: exchanging a and b leaves F unchanged |  |
| semidefinite coupling and dimension | Thm 4.8(a) | A | True | 16 random Gaussian-rational PSD couplings of rank 1 to 5, indefinite resolvent: c_n = u^H M^(n-1) v for 1 <= n <= 40 |  |
| semidefinite coupling and dimension | Thm 4.8(b) | A | True | inertia of M = B^H R0 B bounded by the numbers of levels below and above z (exact Sturm counts) |  |
| semidefinite coupling and dimension | Thm 4.8(c) | A | True | eventual vanishing: c_n = 0 for 2 <= n <= r + 1 iff c_n = 0 for all 2 <= n <= 40 |  |
| semidefinite coupling and dimension | Thm 4.8(c) | A | True | parity classes (n >= 2): squarefree minimal polynomials with positive real roots, order <= rank, zeros <= order - 1 | largest zero count in a class = 0 |
| semidefinite coupling and dimension | Thm 4.8(b) | A | True | positive definite coupling: inertia of M equals inertia of R0 (Sylvester) | inertia of M = (1, 2) |
| semidefinite coupling and dimension | Cor 4.9 | A | True | Berstel realisation of Theorem 4.2: the coupling is indefinite, as Corollary 4.9 requires |  |
| semidefinite coupling and dimension | Thm 4.1, 4.2 | A | True | Jordan block of size 3 (eigenvalue 2): Theorems 4.1 and 4.2 reproduce (n^2+n+4) 2^(n-2) exactly |  |
| semidefinite coupling and dimension | Thm 4.6(b) | A | True | d = 9 couplings: 162-level real symmetric pencil, F(n) = n1^2 - 2 n2^2 - 1 on 864 multi-indices, no padding zeros | dimension 162 |
| semidefinite coupling and dimension | Prop 7.1 | A | True | Proposition 7.1: generic ray recurrences of polynomial arrays have order sum(deg_j + 1) | degrees [2, 2]: ray order 6, lower bound 6, real construction 36; degrees [1, 1, 1]: ray order 6, lower bound 6, real construction 48; degrees [0, 0]: ray order 2, lower bound 2, real construction 4; degrees [3]: ray order 4, lower bound 4, real construction 8 |
| semidefinite coupling and dimension | Prop 7.1 | A | True | d = 1: Q(n) = n^3 - 8 realised in dimension 4 = deg Q + 1, so the bound of Proposition 7.1 is attained |  |
| Diophantine encoding | Thm 4.6(c) | A | True | Q~ = 0 iff (Q = 0 and t = 1); Q~(0,0) = Q(0)^2 + 1 (25 random Q, boxes 7^d x 4) |  |
| Diophantine encoding | Thm 4.6(c) | A | True | Realised arrays of Q~: support not upward closed when Q has a zero, full support otherwise | {'Q = n1 - 2': (True, False, True), 'Q = 2 n1 + 1': (True, True, True)} |
| Diophantine encoding | Thm 4.6(c) | A | True | Q(0) != 0 and Q has a zero: (0,0) in the support, support not upward closed |  |
| accretive symmetriser | Thm 5.5 | A | True | ||J_m||_2 < 2 for m = 1..6 (4I - J J^T positive definite) | gives delta > 1/4 for every staircase |
| accretive symmetriser | Thm 5.5 | A | True | staircase [2, 2]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [2, 2]: D = 18, delta >= 1/4, B <= 61/16, q = 4/3969, exact threshold about 0.1648 |
| accretive symmetriser | Thm 5.5 | A | True | staircase [1, 2, 1]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [1, 2, 1]: D = 36, delta >= 1/4, B <= 61/16, q = 4/3969, exact threshold about 0.1818 |
| accretive symmetriser | Thm 5.5 | A | True | staircase [1, 1, 1, 1]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [1, 1, 1, 1]: D = 64, delta >= 1/4, B <= 7/4, q = 1/225, exact threshold about 0.2578 |
| accretive symmetriser | Thm 5.5 | A | True | staircase [3, 1]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [3, 1]: D = 16, delta >= 1/4, B <= 215/32, q = 16/47961, exact threshold about 0.3460 |
| accretive symmetriser | Thm 5.5 | A | True | Theorem 5.5 for 6 triples of random positive-stable factors (Gershgorin-dominant) | 6/6 |
| accretive symmetriser, sharper bounds | Thm 5.8 | A | True | staircase [1, 1]: improved bounds valid and ordered; exact threshold enclosure | degrees [1, 1]: Theorem 5.5 q = 1/225 (0.00444); Theorem 5.8(ii) q = 1/25 (0.04000); finite sum 0.06250; threshold enclosed in [0.466873, 0.466874] by exact LDL; two-block rational q = 0.24994 admissible (the exact threshold is certified in Theorem 5.11(e)) |
| accretive symmetriser, sharper bounds | Thm 5.8 | A | True | staircase [2, 2]: improved bounds valid and ordered; exact threshold enclosure | degrees [2, 2]: Theorem 5.5 q = 4/3969 (0.00101); Theorem 5.8(ii) q = 1/49 (0.02041); finite sum 0.02778; threshold enclosed in [0.164804, 0.164804] by exact LDL; two-block rational q = 0.11110 admissible (the exact threshold is certified in Theorem 5.11(e)) |
| accretive symmetriser, sharper bounds | Thm 5.8 | A | True | staircase [3, 3]: improved bounds valid and ordered; exact threshold enclosure | degrees [3, 3]: Theorem 5.5 q = 16/47961 (0.00033); Theorem 5.8(ii) q = 64/5625 (0.01138); finite sum 0.01426; threshold enclosed in [0.081331, 0.081332] by exact LDL; two-block rational q = 0.05703 admissible (the exact threshold is certified in Theorem 5.11(e)) |
| accretive symmetriser, sharper bounds | Thm 5.8 | A | True | staircase [1, 2, 1]: improved bounds valid and ordered; exact threshold enclosure | degrees [1, 2, 1]: Theorem 5.5 q = 4/3969 (0.00101); Theorem 5.8(ii) q = 1/49 (0.02041); finite sum 0.02117; threshold enclosed in [0.181799, 0.181800] by exact LDL |
| accretive symmetriser, sharper bounds | Thm 5.8 | A | True | staircase [2, 2, 2]: improved bounds valid and ordered; exact threshold enclosure | degrees [2, 2, 2]: Theorem 5.5 q = 4/3969 (0.00101); Theorem 5.8(ii) q = 1/49 (0.02041); finite sum 0.02117; threshold enclosed in [0.130563, 0.130564] by exact LDL |
| accretive symmetriser, sharper bounds | Thm 5.8 | A | True | staircase [1, 1, 1, 1]: improved bounds valid and ordered; exact threshold enclosure | degrees [1, 1, 1, 1]: Theorem 5.5 q = 1/225 (0.00444); Theorem 5.8(ii) q = 1/25 (0.04000); finite sum 0.04053; threshold enclosed in [0.257790, 0.257791] by exact LDL |
| accretive symmetriser, sharper bounds | Thm 5.8 | B | True | staircase [2, 2]: condition number of W + W^T at the two admissible q | kappa in [16273.2, 16273.2] (Theorem 5.5) and [810.197, 810.198] (Theorem 5.8), certified by exact LDL^T bounds |
| accretive symmetriser, sharper bounds | Thm 5.8 | B | True | staircase [1, 2, 1]: condition number of W + W^T at the two admissible q | kappa in [6.75402e+06, 6.75403e+06] (Theorem 5.5) and [16768.7, 16768.8] (Theorem 5.8), certified by exact LDL^T bounds |
| symmetriser theory | Thm 5.11 | A | True | staircase [1, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.466873708001, 0.466873708001], width 2^-40; minimal polynomial of degree 2; tau of degree 4; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above; the minimal polynomial divides the reversed characteristic polynomial of (U_1 C_2)^T U_1 C_2 |
| symmetriser theory | Thm 5.11 | A | True | staircase [2, 2]: admissible set is (0, q*), q* exact algebraic | q* in (0.164804323372, 0.164804323372], width 2^-40; minimal polynomial of degree 9; tau of degree 9; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above; the minimal polynomial divides the reversed characteristic polynomial of (U_1 C_2)^T U_1 C_2 |
| symmetriser theory | Thm 5.11 | A | True | staircase [3, 3]: admissible set is (0, q*), q* exact algebraic | q* in (0.081331952866, 0.081331952867], width 2^-40; minimal polynomial of degree 12; tau of degree 16; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above; the minimal polynomial divides the reversed characteristic polynomial of (U_1 C_2)^T U_1 C_2 |
| symmetriser theory | Thm 5.11 | A | True | staircase [1, 1, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.305572809000, 0.305572809000], width 2^-40; minimal polynomial of degree 2; tau of degree 8; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| symmetriser theory | Thm 5.11 | A | True | staircase [1, 2, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.181799680441, 0.181799680441], width 2^-40; minimal polynomial of degree 6; tau of degree 12; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| symmetriser theory | Thm 5.11 | A | True | staircase [1, 1, 1, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.257790491943, 0.257790491944], width 2^-40; minimal polynomial of degree 8; tau of degree 32; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| symmetriser theory | Thm 5.11 | A | True | staircase [2, 2, 2]: admissible set is (0, q*), q* exact algebraic | q* in (0.130563184080, 0.130563184080], width 2^-40; minimal polynomial of degree 27; tau of degree 27; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| symmetriser theory | Thm 5.11 | A | True | exact bisection (Theorem 5.11(d)) encloses the algebraic threshold | [0.181799650, 0.181799710] contains q* = 0.181799680441 |
| symmetriser theory | Thm 5.12(c) | A | True | counterexample: each M_j symmetrisable, M_1 + M_2 has eigenvalue -1, dual certificate exact | M_1 = [[1,3],[0,1]], M_2 = [[1,0],[3,1]]; certificate Y_1 = Y_2 = vv^T, Z = vv^T/2, v = (1,-1) |
| symmetriser theory | Thm 5.12(d) | A | True | counterexample: cone condition holds for (I, J_2) but no symmetriser exists; certificate Z = e_2 e_2^T | L = {[[a,b],[b,0]]}; every element of the cone sI + tJ_2 has the single eigenvalue s + t >= 0, with s + t = 0 only for the zero matrix |
| symmetriser theory | Thm 5.12(b) | A | True | single matrix: spectrum in Re > 0 plus semisimple 0 gives an explicit symmetriser (12 random cases) | 12/12 exact |
| symmetriser theory | Thm 5.12(a) | A | True | cone elements of staircase families: M W symmetric PSD, zero eigenvalue semisimple, other eigenvalues in Re > 0 | 8 random nonnegative combinations; Routh-Hurwitz criterion in exact arithmetic |
| symmetriser theory | Thm 5.13 | A | True | staircase [1, 1]: L has dimension d m(m+1)/2 with the predicted block form; cone convex, open in L, similarity invariant | dim L = 20 |
| symmetriser theory | Thm 5.13 | A | True | staircase [1, 1, 1]: L has dimension d m(m+1)/2 with the predicted block form; cone convex, open in L, similarity invariant | dim L = 108 |
| symmetriser theory | Thm 5.14(a) | B | True | condition number bound q^-(d-1) kappa_U^2 (1+rho)/(1-rho) | certified: exact LDL^T enclosure of kappa, rational lower bound of the right-hand side, rho < 1 by row sums; [1, 1], q = 1/225: kappa <= 1547 <= 1876; rho < 0.112; [1, 1], q = 1/25: kappa <= 176.6 <= 313.2; rho < 0.335; [2, 2], q = 4/3969: kappa <= 1.627e+04 <= 1.903e+04; rho < 0.106; [2, 2], q = 1/49: kappa <= 810.2 <= 1676; rho < 0.477; [1, 2, 1], q = 4/3969: kappa <= 6.754e+06 <= 1.904e+07; rho < 0.213; [1, 2, 1], q = 1/49: kappa <= 1.677e+04 <= 8.881e+04; rho < 0.960 |
| symmetriser theory | Thm 5.14(c) | B | True | levels of the realised H0 lie within eta ||W - W^T|| / lambda_min(W + W^T) of Re z | certified: R^2 I - (H0 - xi)^2 positive semidefinite in exact Gaussian-rational arithmetic for a rational R^2 below the bound; Pell pencil and n1 n2 n3 - 6 |
| complex energy | Thm 5.1 | C | True | 40 random pencils, Im z > 0: nonzero eigenvalues of V R0 in the open lower half-plane for V PSD, non-real for V indefinite |  |
| complex energy | Thm 5.1 | A | True | 12 singular Hermitian couplings: rank(V R0) = rank((V R0)^2), so the eigenvalue zero is semisimple |  |
| complex energy | Thm 5.2, Cor 5.3 | C | True | Berstel sequence rotated by -i realised at z = i/2 with a positive definite coupling | levels ['5.1675067', '2.2224363e-61', '-5.1675067']; eigenvalues of V ['0.590744', '3.75904', '24.2752']; max relative error 1.37e-47 for n <= 80 |
| complex energy | Thm 5.6 | C | True | PSD pencil for Q in 2 variables at z = (0.0 + 1.0j): F(n) = (-i)^|n| Q(n) | dimension 18, 63 coefficients, max relative error 3.45e-57, smallest eigenvalue of the V_j -4.72e-61 (exactly PSD by congruence), q = 4/3969 |
| complex energy | Thm 5.6 | C | True | PSD pencil for Q in 3 variables at z = (0.3 + 0.25j): F(n) = (-i)^|n| Q(n) | dimension 36, 64 coefficients, max relative error 1.74e-57, smallest eigenvalue of the V_j -4.47e-61 (exactly PSD by congruence), q = 4/3969 |
| complex energy | Thm 5.7 | C | True | Fixed PSD pencil at z = i: H0, V1, V2, a identical for k = 2, 3, 5; only b changes |  |
| complex energy | Thm 5.7 | C | True | Exchange of probes at fixed z: (H0, V_j^T, z, conj b, conj a) gives the same array; V_j^T is PSD |  |
| complex energy | Thm 5.2 | C | True | Theorem 5.2 with Gaussian-rational complex probes x, y, eigenvalues in both half-planes, Im z > 0 and Im z < 0 | max relative residual 1.53e-59 for 0 <= n <= 24 (n = 0 included) |
| complex energy, rational data | Thm 5.10 | A | True | Pell array at z = 1/3 + i: Gaussian-rational Hermitian H0 (36 x 36), PSD V1, V2, F(n) = (-i)^|n| Q(n) exactly | 20 coefficients exact; largest entry of V1 has 306 digits |
| complex energy, rational data | Thm 5.10 | A | True | fixed Gaussian-rational PSD pencil at z = i: H0, V1, V2, a identical for k = 1, 2, 3, 6; only b changes; F exact | dimension 16 |
| complex energy, rational data | Thm 5.10 | A | True | Im z < 0: (conj H0, conj V_j, conj z, conj a, conj b) gives the conjugate array exactly; conj V_j is PSD |  |
| complex energy, rational data | Thm 5.10 | A | True | exchange of probes at fixed z: (H0^T, V_j^T, z, conj b, conj a) gives the same array exactly |  |
| rational diagonal H0 | Ex 5.16 | A | True | one coupling, Jordan block of size 2: rational diagonal H0 and Gaussian-rational V >= 0 without doubling | dimension 2 = deg Q + 1 (minimal); W = J^-1 Y; levels ['13/63', '-41/63'] at z = -2/9 + 3i/7; c_n = (-i)^n (n^1 - 3) exactly for n < 30 and five energies, symmetriser 2 eta W |
| rational diagonal H0 | Ex 5.16 | A | True | one coupling, Jordan block of size 3: rational diagonal H0 and Gaussian-rational V >= 0 without doubling | dimension 3 = deg Q + 1 (minimal); W = J^-1 Y; levels ['67/63', '-2/9', '-95/63'] at z = -2/9 + 3i/7; c_n = (-i)^n (n^2 - 3) exactly for n < 30 and five energies, symmetriser 2 eta W |
| rational diagonal H0 | Ex 5.16 | A | True | one coupling, Jordan block of size 4: rational diagonal H0 and Gaussian-rational V >= 0 without doubling | dimension 4 = deg Q + 1 (minimal); W = J^-1 Y; levels ['67/63', '13/63', '-41/63', '-95/63'] at z = -2/9 + 3i/7; c_n = (-i)^n (n^3 - 3) exactly for n < 30 and five energies, symmetriser 2 eta W |
| rational diagonal H0 | Prop 5.15(a) | A | True | criterion of Proposition 5.15(a) detects irrational levels for the (1,1) staircase symmetriser of Theorem 5.5 | eigenvalues of i eta (W+W^T)^-1 (W-W^T) not all rational |
| rational diagonal H0 | Prop 5.15(b) | A | True | scalar H0 excluded: every staircase matrix M_j is non-diagonalisable | M_j (M_j - I) is nonzero, so M_j is not similar to a Hermitian matrix |
| sign-balanced pencils | Prop 6.1 | A | True | 24 sign-balanced pencils (12 definite, 12 indefinite direct sums), one to three couplings: F(n) = 0 exactly when no path of nonzero weight exists | 24/24 |
| realisation dimension | Thm 7.2(a,c) | A | True | product of 2 one-variable polynomials: chain dimension equals the lower bound | D = 5 = sum (deg + 1); staircase dimension would be 12; phase-triangular symmetriser exact at q = 1/121 |
| realisation dimension | Thm 7.2(a,c) | A | True | product of 3 one-variable polynomials: chain dimension equals the lower bound | D = 9 = sum (deg + 1); staircase dimension would be 72; phase-triangular symmetriser exact at q = 1/130 |
| realisation dimension | Thm 7.2(a,c) | A | True | product of 4 one-variable polynomials: chain dimension equals the lower bound | D = 8 = sum (deg + 1); staircase dimension would be 64; phase-triangular symmetriser exact at q = 1/3 |
| realisation dimension | Thm 7.2(a,c) | A | True | product of 3 one-variable polynomials: chain dimension equals the lower bound | D = 9 = sum (deg + 1); staircase dimension would be 45; phase-triangular symmetriser exact at q = 1/54 |
| realisation dimension | Thm 7.2(b) | A | True | Pell array n1^2 - 2 n2^2 - 1: chain of dimension 7 (lower bound 6; staircase 18) | zeros on 40 x 30 orders [(1, 0), (3, 2), (17, 12)]; symmetriser exact at q = 1/4 |
| realisation dimension | Thm 7.2(b) | A | True | Pell array: real symmetric pencil of dimension 14 at real energy (previously 36) | exact on 25 x 20 orders |
| realisation dimension | Thm 7.2(b) | A | True | Pell array: Gaussian-rational Hermitian pencil with positive semidefinite couplings, dimension 14 (previously 36) | F(n) = (-i)^|n| Q(n) exactly on 10 x 8 orders |
| realisation dimension | Thm 7.2(b) | A | True | additively separable array in 3 variables: dimension at most the lower bound plus d - 1 | D = 10, lower bound 8 |
| realisation dimension | Thm 7.2(b) | A | True | additively separable array in 4 variables: dimension at most the lower bound plus d - 1 | D = 13, lower bound 10 |
| realisation dimension | Thm 7.2(d) | A | True | Pell: tensor-train chain realisation | unfolding ranks [1, 2, 1]; D = 7 (lower bound 6, staircase 18); symmetriser exact |
| realisation dimension | Thm 7.2(d) | A | True | x^3 + y^3 - z^3: tensor-train chain realisation | unfolding ranks [1, 2, 2, 1]; D = 14 (lower bound 12, staircase 192); symmetriser exact |
| realisation dimension | Thm 7.2(d) | A | True | Markov x^2 + y^2 + z^2 - 3xyz: tensor-train chain realisation | unfolding ranks [1, 3, 3, 1]; D = 15 (lower bound 9, staircase 81); symmetriser exact |
| realisation dimension | Thm 7.2(d) | A | True | random sparse, degrees [2, 1, 1]: tensor-train chain realisation | unfolding ranks [1, 2, 2, 1]; D = 10 (lower bound 7, staircase 36); symmetriser exact |
| realisation dimension | Thm 7.2(d) | A | True | random sparse, degrees [1, 1, 3, 2]: tensor-train chain realisation | unfolding ranks [1, 2, 3, 3, 1]; D = 21 (lower bound 11, staircase 192); symmetriser exact |
| realisation dimension | Thm 7.2(d) | A | True | random sparse, degrees [3, 2, 2]: tensor-train chain realisation | unfolding ranks [1, 2, 2, 1]; D = 14 (lower bound 10, staircase 108); symmetriser exact |
| realisation dimension | Thm 7.2(d) | A | True | random sparse, degrees [1, 1, 1, 2]: tensor-train chain realisation | unfolding ranks [1, 2, 3, 3, 1]; D = 17 (lower bound 9, staircase 96); symmetriser exact |
| realisation dimension | Thm 7.2(d) | A | True | random sparse, degrees [1, 3]: tensor-train chain realisation | unfolding ranks [1, 2, 1]; D = 9 (lower bound 6, staircase 16); symmetriser exact |
| realisation dimension | Cor 7.3(b) | A | True | parameter family with degrees [2, 2]: one fixed chain pencil, only y depends on the parameter | D = 12 < 2 prod(deg + 1) = 18; staircase 18; X_j, x and the symmetriser identical for six parameter values |
| realisation dimension | Cor 7.3(b) | A | True | parameter family with degrees [1, 2, 1]: one fixed chain pencil, only y depends on the parameter | D = 20 < 2 prod(deg + 1) = 24; staircase 36; X_j, x and the symmetriser identical for six parameter values |
| realisation dimension | Prop 7.4(b) | A | True | d copies of one coupling: F(n) = |W(n)| c_|n| for d = 2, 3 (indefinite resolvent) | exact on 5^d multi-indices; zeros of F correspond to zeros of the one-coupling sequence |
| certified verification | Thm 3.1(f) | B | True | certificate 01: near-degenerate roots, eps = 1e-8 | zero set []; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 02: near-degenerate roots, eps = 1e-16 | zero set []; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 03: near-degenerate roots, eps = 1e-24 | zero set []; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 04: sign-change bound attained, beta = (1,-6,15) | zero set [2, 4]; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 05: close roots, weights of opposite sign | zero set [0]; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 06: small nonzero weight 1e-30 | zero set []; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 07: complex weights, Re and Im with different sign patterns | zero set []; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 08: complex weights with common zeros | zero set [2, 4]; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 09: negative definite resolvent | zero set []; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 10: singular coupling | zero set []; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 11: zero coupling (both classes vanish) | zero set ['all n >= 2 with n = 0 mod 2', 'all n >= 1 with n = 1 mod 2']; regime definite; accepted by the independent verifier |
| certified verification | Thm 3.1(f) | B | True | certificate 12: odd class vanishes identically | zero set ['all n >= 1 with n = 1 mod 2']; regime definite; accepted by the independent verifier |
| certified verification | Thm 4.8(d) | B | True | certificate 13: rank-one PSD coupling, indefinite resolvent | zero set [1, 'all n >= 2 with n = 0 mod 2', 'all n >= 3 with n = 1 mod 2']; regime semidefinite coupling; accepted by the independent verifier |
| certified verification | Thm 4.8(d) | B | True | certificate 14: positive definite coupling, indefinite resolvent | zero set []; regime semidefinite coupling; accepted by the independent verifier |
| certified verification | Thm 4.8(d) | B | True | certificate 15: Gaussian-rational PSD coupling, indefinite resolvent | zero set []; regime semidefinite coupling; accepted by the independent verifier |
| certified verification | Prop 8.1 | B | True | algebraic certificate 01: Q(sqrt 2), zero at n = 3 | zero set [3]; verifier run as an isolated process, instance compared with a separate file |
| certified verification | Prop 8.1 | B | True | algebraic certificate 02: Q(sqrt 5), sign-change bound attained | zero set [2, 4]; verifier run as an isolated process, instance compared with a separate file |
| certified verification | Prop 8.1 | B | True | algebraic certificate 03: cubic field x^3 - 3x + 1, non-diagonal coupling | zero set []; verifier run as an isolated process, instance compared with a separate file |
| certified verification | Thm 3.1(f) | B | True | true zero sets of the two adversarial instances found: n = 22 and n = 2 |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: one zero removed from a component |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: final zero set replaced by the empty set |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: a parity class deleted |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: class zero list emptied |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: false sign pattern |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: exceptional orders omitted |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: shortened sign list hiding the zero at n = 22 |  |
| certified verification | Thm 3.1(f) | B | True | forged certificate rejected: location bound understated at A = 1, hiding the zero at n = 2 |  |
| verifier robustness | Prop 8.2 | B | True | genuine certificates accepted (15 rational, 3 algebraic) | 18/18 accepted; expected zero sets reproduced |
| verifier robustness | Prop 8.1 | B | True | algebraic data outside the totally definite class are refused by the generator | Q(sqrt 2) with an embedding that makes the resolvent indefinite |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: missing roots | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong intervals | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: overlapping intervals | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong minimal polynomial | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong recurrence coefficient | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong weight sign | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: missing weight sign | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: fake eventual vanishing | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: missing parity class | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: missing imaginary component | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: missing exceptional orders | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong upper bound | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong lower bound | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: truncated zero set | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: added fake zero | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: hidden real zero | 2/2 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong input matrix | 2/2 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: corrupted metadata | 3/3 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: duplicate JSON keys | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: invalid rationals | 5/5 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: zero denominator | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: wrong dimension | 2/2 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: non-Hermitian definite coupling | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: reducible field polynomial | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | forged certificates rejected: zero-degree exponential component | 1/1 rejected |
| verifier robustness | Prop 8.2 | B | True | mutation testing: no mutated certificate accepted with a different zero set or instance | 720 mutants; 642 rejected; 78 accepted with unchanged claims (weakened but valid bounds or untouched text); 0 false acceptances |
| verifier robustness | Prop 8.2 | B | True | property-based testing: 40 random instances certified, accepted and consistent with direct evaluation to n = 60 | definite resolvents and semidefinite couplings with indefinite resolvent |
| verifier robustness | Prop 8.2 | B | True | malformed and inconsistent inputs, including resource limits (27 cases) | 25 rejected, 2 resource-limited; none accepted; separate from the 34 forged certificates |
| verifier robustness | Prop 8.2 | B | True | additional genuine edge certificates accepted (3 cases) | 3/3 accepted: an identically vanishing parity class, a purely irrational algebraic sequence, and complex probes with vanishing real part; zero sets [['all n >= 1 with n = 1 mod 2'], [3], []] |
| verifier domain and boundary regression | Prop 8.2 | B | True | non-Hermitian coupling in definite regime: both implementations refuse |  |
| verifier domain and boundary regression | Prop 8.2 | B | True | reducible number-field polynomial: both implementations refuse |  |
| verifier domain and boundary regression | Prop 8.1 | B | True | exact irreducibility: linear, quadratic, cubic, quartic and rational coefficients |  |
| verifier domain and boundary regression | Prop 8.2 | B | True | resource budget distinguished from invalidity; unlimited replay |  |
| verifier domain and boundary regression | Prop 8.2 | B | True | irreducibility work budget distinguished from invalidity |  |
| verifier domain and boundary regression | Prop 8.2 | B | True | 5001-digit exact rational certificate accepted |  |
| verifier domain and boundary regression | Prop 8.1 | B | True | near-zero conjugate separation beyond 400 bisections |  |
| verifier domain and boundary regression | Thm 3.1(f) | B | True | near-coincident characteristic roots separated exactly |  |
| verifier robustness | Prop 8.2 | B | True | line coverage measurement (diagnostic, not a soundness proof) | 546 of 553 executable lines (98.7 %), command-line block excluded |
| benchmarks | Sec 8.4 | A | True | benchmark table written (17 families, 2 to 9 blocks) | results/benchmarks.csv; exact q values ordered q(5.5) <= q(5.8) < q* |
| benchmarks | Sec 8.4 | B | True | condition numbers in the benchmark table | 29 certified enclosures (exact LDL^T and rational Rayleigh quotients), relative width below 1e-5; the reported value is the upper end |
