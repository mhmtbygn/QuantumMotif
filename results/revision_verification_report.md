# Revision verification report

The original full run executed 168 checks (100 A, 61 B, 7 C), all successful. In the revised package the 29 original verifier-robustness checks are replaced by 40 freshly executed checks, all successful. The consolidated catalogue contains 179 checks (100 A, 72 B, 7 C): 139 retained results and 40 fresh results. This is not a claim of a completed full rerun of version 1.3.0.

The revised independent verifier rejected 34 of 34 forged certificates in 25 classes and accepted 18 of 18 genuine certificates. Of 720 mutants, 642 were rejected and 78 accepted with equivalent claims; no false acceptance was observed. Forty property-based instances and eight new boundary checks passed. Of 27 structural cases, 25 were rejected and two returned RESOURCE_LIMIT; none was accepted. Three additional genuine edge certificates were accepted. Line coverage was 98.7% (553 executable lines, seven unreached). These tests are evidence, not a proof of correctness.

| No. | Provenance | Result | Category | Check | Outcome |
|---:|---|---|---|---|---|
| 1 | original full run (v1.2.0) | Thm 3.1(d) | A | zero coupling, H0=-I, z=0, V=0, a=b | c0=5, c1..c30 all zero |
| 2 | original full run (v1.2.0) | Thm 3.1(d) | A | eventually zero with V != 0 (a in kernel direction) | c0=1, c_n=0 for 1<=n<=30 |
| 3 | original full run (v1.2.0) | Thm 3.1(a) | A | zero eigenvalue weight enters c0 only (convention 0^0 = 1) | c0 = sum of all weights; c_n for n>=1 = sum over nonzero eigenvalues |
| 4 | original full run (v1.2.0) | Thm 3.1(b),(d) | A | whole odd class vanishes, even class has one active root and no zero | beta(1)=0, K0=1 |
| 5 | original full run (v1.2.0) | Thm 3.1(b) | A | sign-change bound attained (beta = 1, -6, 15) | even zeros [2, 4], odd zeros [] |
| 6 | original full run (v1.2.0) | Thm 3.1(c) | A | location bound (c) for the same instance, evaluated exactly | (9/4)^m <= 21 forces m <= 3; zeros at m = 1, 2 |
| 7 | original full run (v1.2.0) | Thm 3.1(b) | A | complex weights: bound uses the smaller sign-change count | Re has 2 changes, Im has 0; no zero |
| 8 | original full run (v1.2.0) | Thm 3.1(e) | A | a = b: c_2m != 0 for all m >= 1 unless V R0 a = 0 (15 pencils) |  |
| 9 | original full run (v1.2.0) | Thm 3.1 | A | 20 random definite pencils: classes have squarefree positive real minimal polynomials, zeros <= K_r - 1, eventual vanishing <=> c_1..c_D = 0 | 20/20 pencils, N = 120, largest zero count in a class = 0 |
| 10 | original full run (v1.2.0) | Prop 3.2 | A | 10 rays of two-coupling definite pencils: ray recurrence squarefree with real roots | 10/10 |
| 11 | original full run (v1.2.0) | Thm 3.3(a) | A | d = 1: constant array realised (H0=-1, z=0, V=1) |  |
| 12 | original full run (v1.2.0) | Thm 3.3(b) | A | d = 1: constant times real exponential realised |  |
| 13 | original full run (v1.2.0) | Thm 3.3(c) | A | multinomial x constant x exponential realised for d = 2 (no contradiction with Prop 3.4) |  |
| 14 | original full run (v1.2.0) | Thm 3.3(c) proof | A | falling-factorial identity: sum multinom * n1 * x^n = k x1 (x1+x2)^(k-1) |  |
| 15 | original full run (v1.2.0) | Thm 3.3(a) proof | A | Q(n) = n1, d = 2: generic ray generating function has a double pole |  |
| 16 | original full run (v1.2.0) | Prop 3.4 | A | 2^a + 3^b = 5^c on 13^3 points | zeros [(1, 1, 1), (2, 0, 1), (4, 2, 2)] |
| 17 | original full run (v1.2.0) | Example 3.5 | A | c_n = L_(n+3) - 6, no zero for n <= 400 |  |
| 18 | original full run (v1.2.0) | Example 3.5 | A | c_n = 0 mod M solvable for every 2 <= M <= 500 |  |
| 19 | original full run (v1.2.0) | Example 4.4 | A | Example 4.4: printed matrices reproduce Berstel's sequence for n <= 600 | zeros [0, 1, 4, 6, 13, 52] |
| 20 | original full run (v1.2.0) | Example 4.4 | A | Example 4.4: amplitude equals -g^2/(4g^3-4g^2+2g-1) |  |
| 21 | original full run (v1.2.0) | Example 4.4 | A | Example 4.4: probe energy lies inside the spectral hull |  |
| 22 | original full run (v1.2.0) | Thm 4.1 | A | Theorem 4.1 realisation of Berstel's sequence (dimension 3) |  |
| 23 | original full run (v1.2.0) | Thm 4.1 | A | Theorem 4.1 on 8 random rational recurrences of order 2 to 5 |  |
| 24 | original full run (v1.2.0) | Thm 4.2 | A | Theorem 4.2: explicit dilation reproduces 5 recurrences for n < 150, always indefinite | order, input bits, output bits: 3, 3, 3; 3, 6, 6; 5, 6, 6; 8, 6, 5; 12, 6, 6 |
| 25 | original full run (v1.2.0) | Lemma 4.5 | A | Lemma 4.5: word sums equal n1^2 - 2 n2^2 - 1 on 25 x 20 points |  |
| 26 | original full run (v1.2.0) | Thm 4.6 | A | Theorem 4.6: 36-level real symmetric pencil, F(n) = n1^2 - 2 n2^2 - 1 on 60 x 45 points | zeros [(1, 0), (3, 2), (17, 12)]; dimension 36 |
| 27 | original full run (v1.2.0) | Thm 4.6 | A | Theorem 4.6 on six random polynomials in two and three variables |  |
| 28 | original full run (v1.2.0) | Thm 4.7 | A | Fixed pencil: H0, V1, V2, z, a identical for k = 2,3,5,6,7; only b changes; F = Q_k |  |
| 29 | original full run (v1.2.0) | Thm 4.7 | A | Real case: exchanging a and b leaves F unchanged |  |
| 30 | original full run (v1.2.0) | Thm 4.8(a) | A | 16 random Gaussian-rational PSD couplings of rank 1 to 5, indefinite resolvent: c_n = u^H M^(n-1) v for 1 <= n <= 40 |  |
| 31 | original full run (v1.2.0) | Thm 4.8(b) | A | inertia of M = B^H R0 B bounded by the numbers of levels below and above z (exact Sturm counts) |  |
| 32 | original full run (v1.2.0) | Thm 4.8(c) | A | eventual vanishing: c_n = 0 for 2 <= n <= r + 1 iff c_n = 0 for all 2 <= n <= 40 |  |
| 33 | original full run (v1.2.0) | Thm 4.8(c) | A | parity classes (n >= 2): squarefree minimal polynomials with positive real roots, order <= rank, zeros <= order - 1 | largest zero count in a class = 0 |
| 34 | original full run (v1.2.0) | Thm 4.8(b) | A | positive definite coupling: inertia of M equals inertia of R0 (Sylvester) | inertia of M = (1, 2) |
| 35 | original full run (v1.2.0) | Cor 4.9 | A | Berstel realisation of Theorem 4.2: the coupling is indefinite, as Corollary 4.9 requires |  |
| 36 | original full run (v1.2.0) | Thm 4.1, 4.2 | A | Jordan block of size 3 (eigenvalue 2): Theorems 4.1 and 4.2 reproduce (n^2+n+4) 2^(n-2) exactly |  |
| 37 | original full run (v1.2.0) | Thm 4.6(b) | A | d = 9 couplings: 162-level real symmetric pencil, F(n) = n1^2 - 2 n2^2 - 1 on 864 multi-indices, no padding zeros | dimension 162 |
| 38 | original full run (v1.2.0) | Prop 7.1 | A | Proposition 7.1: generic ray recurrences of polynomial arrays have order sum(deg_j + 1) | degrees [2, 2]: ray order 6, lower bound 6, real construction 36; degrees [1, 1, 1]: ray order 6, lower bound 6, real construction 48; degrees [0, 0]: ray order 2, lower bound 2, real construction 4; degrees [3]: ray order 4, lower bound 4, real construction 8 |
| 39 | original full run (v1.2.0) | Prop 7.1 | A | d = 1: Q(n) = n^3 - 8 realised in dimension 4 = deg Q + 1, so the bound of Proposition 7.1 is attained |  |
| 40 | original full run (v1.2.0) | Thm 4.6(c) | A | Q~ = 0 iff (Q = 0 and t = 1); Q~(0,0) = Q(0)^2 + 1 (25 random Q, boxes 7^d x 4) |  |
| 41 | original full run (v1.2.0) | Thm 4.6(c) | A | Realised arrays of Q~: support not upward closed when Q has a zero, full support otherwise | {'Q = n1 - 2': (True, False, True), 'Q = 2 n1 + 1': (True, True, True)} |
| 42 | original full run (v1.2.0) | Thm 4.6(c) | A | Q(0) != 0 and Q has a zero: (0,0) in the support, support not upward closed |  |
| 43 | original full run (v1.2.0) | Thm 5.5 | A | ||J_m||_2 < 2 for m = 1..6 (4I - J J^T positive definite) | gives delta > 1/4 for every staircase |
| 44 | original full run (v1.2.0) | Thm 5.5 | A | staircase [2, 2]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [2, 2]: D = 18, delta >= 1/4, B <= 61/16, q = 4/3969, exact threshold about 0.1648 |
| 45 | original full run (v1.2.0) | Thm 5.5 | A | staircase [1, 2, 1]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [1, 2, 1]: D = 36, delta >= 1/4, B <= 61/16, q = 4/3969, exact threshold about 0.1818 |
| 46 | original full run (v1.2.0) | Thm 5.5 | A | staircase [1, 1, 1, 1]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [1, 1, 1, 1]: D = 64, delta >= 1/4, B <= 7/4, q = 1/225, exact threshold about 0.2578 |
| 47 | original full run (v1.2.0) | Thm 5.5 | A | staircase [3, 1]: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q | degrees [3, 1]: D = 16, delta >= 1/4, B <= 215/32, q = 16/47961, exact threshold about 0.3460 |
| 48 | original full run (v1.2.0) | Thm 5.5 | A | Theorem 5.5 for 6 triples of random positive-stable factors (Gershgorin-dominant) | 6/6 |
| 49 | original full run (v1.2.0) | Thm 5.8 | A | staircase [1, 1]: improved bounds valid and ordered; exact threshold enclosure | degrees [1, 1]: Theorem 5.5 q = 1/225 (0.00444); Theorem 5.8(ii) q = 1/25 (0.04000); finite sum 0.06250; threshold enclosed in [0.466873, 0.466874] by exact LDL; two-block rational q = 0.24994 admissible (the exact threshold is certified in Theorem 5.11(e)) |
| 50 | original full run (v1.2.0) | Thm 5.8 | A | staircase [2, 2]: improved bounds valid and ordered; exact threshold enclosure | degrees [2, 2]: Theorem 5.5 q = 4/3969 (0.00101); Theorem 5.8(ii) q = 1/49 (0.02041); finite sum 0.02778; threshold enclosed in [0.164804, 0.164804] by exact LDL; two-block rational q = 0.11110 admissible (the exact threshold is certified in Theorem 5.11(e)) |
| 51 | original full run (v1.2.0) | Thm 5.8 | A | staircase [3, 3]: improved bounds valid and ordered; exact threshold enclosure | degrees [3, 3]: Theorem 5.5 q = 16/47961 (0.00033); Theorem 5.8(ii) q = 64/5625 (0.01138); finite sum 0.01426; threshold enclosed in [0.081331, 0.081332] by exact LDL; two-block rational q = 0.05703 admissible (the exact threshold is certified in Theorem 5.11(e)) |
| 52 | original full run (v1.2.0) | Thm 5.8 | A | staircase [1, 2, 1]: improved bounds valid and ordered; exact threshold enclosure | degrees [1, 2, 1]: Theorem 5.5 q = 4/3969 (0.00101); Theorem 5.8(ii) q = 1/49 (0.02041); finite sum 0.02117; threshold enclosed in [0.181799, 0.181800] by exact LDL |
| 53 | original full run (v1.2.0) | Thm 5.8 | A | staircase [2, 2, 2]: improved bounds valid and ordered; exact threshold enclosure | degrees [2, 2, 2]: Theorem 5.5 q = 4/3969 (0.00101); Theorem 5.8(ii) q = 1/49 (0.02041); finite sum 0.02117; threshold enclosed in [0.130563, 0.130564] by exact LDL |
| 54 | original full run (v1.2.0) | Thm 5.8 | A | staircase [1, 1, 1, 1]: improved bounds valid and ordered; exact threshold enclosure | degrees [1, 1, 1, 1]: Theorem 5.5 q = 1/225 (0.00444); Theorem 5.8(ii) q = 1/25 (0.04000); finite sum 0.04053; threshold enclosed in [0.257790, 0.257791] by exact LDL |
| 55 | original full run (v1.2.0) | Thm 5.8 | B | staircase [2, 2]: condition number of W + W^T at the two admissible q | kappa in [16273.2, 16273.2] (Theorem 5.5) and [810.197, 810.198] (Theorem 5.8), certified by exact LDL^T bounds |
| 56 | original full run (v1.2.0) | Thm 5.8 | B | staircase [1, 2, 1]: condition number of W + W^T at the two admissible q | kappa in [6.75402e+06, 6.75403e+06] (Theorem 5.5) and [16768.7, 16768.8] (Theorem 5.8), certified by exact LDL^T bounds |
| 57 | original full run (v1.2.0) | Thm 5.11 | A | staircase [1, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.466873708001, 0.466873708001], width 2^-40; minimal polynomial of degree 2; tau of degree 4; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above; the minimal polynomial divides the reversed characteristic polynomial of (U_1 C_2)^T U_1 C_2 |
| 58 | original full run (v1.2.0) | Thm 5.11 | A | staircase [2, 2]: admissible set is (0, q*), q* exact algebraic | q* in (0.164804323372, 0.164804323372], width 2^-40; minimal polynomial of degree 9; tau of degree 9; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above; the minimal polynomial divides the reversed characteristic polynomial of (U_1 C_2)^T U_1 C_2 |
| 59 | original full run (v1.2.0) | Thm 5.11 | A | staircase [3, 3]: admissible set is (0, q*), q* exact algebraic | q* in (0.081331952866, 0.081331952867], width 2^-40; minimal polynomial of degree 12; tau of degree 16; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above; the minimal polynomial divides the reversed characteristic polynomial of (U_1 C_2)^T U_1 C_2 |
| 60 | original full run (v1.2.0) | Thm 5.11 | A | staircase [1, 1, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.305572809000, 0.305572809000], width 2^-40; minimal polynomial of degree 2; tau of degree 8; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| 61 | original full run (v1.2.0) | Thm 5.11 | A | staircase [1, 2, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.181799680441, 0.181799680441], width 2^-40; minimal polynomial of degree 6; tau of degree 12; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| 62 | original full run (v1.2.0) | Thm 5.11 | A | staircase [1, 1, 1, 1]: admissible set is (0, q*), q* exact algebraic | q* in (0.257790491943, 0.257790491944], width 2^-40; minimal polynomial of degree 8; tau of degree 32; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| 63 | original full run (v1.2.0) | Thm 5.11 | A | staircase [2, 2, 2]: admissible set is (0, q*), q* exact algebraic | q* in (0.130563184080, 0.130563184080], width 2^-40; minimal polynomial of degree 27; tau of degree 27; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points below and not at 7 grid points above |
| 64 | original full run (v1.2.0) | Thm 5.11 | A | exact bisection (Theorem 5.11(d)) encloses the algebraic threshold | [0.181799650, 0.181799710] contains q* = 0.181799680441 |
| 65 | original full run (v1.2.0) | Thm 5.12(c) | A | counterexample: each M_j symmetrisable, M_1 + M_2 has eigenvalue -1, dual certificate exact | M_1 = [[1,3],[0,1]], M_2 = [[1,0],[3,1]]; certificate Y_1 = Y_2 = vv^T, Z = vv^T/2, v = (1,-1) |
| 66 | original full run (v1.2.0) | Thm 5.12(d) | A | counterexample: cone condition holds for (I, J_2) but no symmetriser exists; certificate Z = e_2 e_2^T | L = {[[a,b],[b,0]]}; every element of the cone sI + tJ_2 has the single eigenvalue s + t >= 0, with s + t = 0 only for the zero matrix |
| 67 | original full run (v1.2.0) | Thm 5.12(b) | A | single matrix: spectrum in Re > 0 plus semisimple 0 gives an explicit symmetriser (12 random cases) | 12/12 exact |
| 68 | original full run (v1.2.0) | Thm 5.12(a) | A | cone elements of staircase families: M W symmetric PSD, zero eigenvalue semisimple, other eigenvalues in Re > 0 | 8 random nonnegative combinations; Routh-Hurwitz criterion in exact arithmetic |
| 69 | original full run (v1.2.0) | Thm 5.13 | A | staircase [1, 1]: L has dimension d m(m+1)/2 with the predicted block form; cone convex, open in L, similarity invariant | dim L = 20 |
| 70 | original full run (v1.2.0) | Thm 5.13 | A | staircase [1, 1, 1]: L has dimension d m(m+1)/2 with the predicted block form; cone convex, open in L, similarity invariant | dim L = 108 |
| 71 | original full run (v1.2.0) | Thm 5.14(a) | B | condition number bound q^-(d-1) kappa_U^2 (1+rho)/(1-rho) | certified: exact LDL^T enclosure of kappa, rational lower bound of the right-hand side, rho < 1 by row sums; [1, 1], q = 1/225: kappa <= 1547 <= 1876; rho < 0.112; [1, 1], q = 1/25: kappa <= 176.6 <= 313.2; rho < 0.335; [2, 2], q = 4/3969: kappa <= 1.627e+04 <= 1.903e+04; rho < 0.106; [2, 2], q = 1/49: kappa <= 810.2 <= 1676; rho < 0.477; [1, 2, 1], q = 4/3969: kappa <= 6.754e+06 <= 1.904e+07; rho < 0.213; [1, 2, 1], q = 1/49: kappa <= 1.677e+04 <= 8.881e+04; rho < 0.960 |
| 72 | original full run (v1.2.0) | Thm 5.14(c) | B | levels of the realised H0 lie within eta ||W - W^T|| / lambda_min(W + W^T) of Re z | certified: R^2 I - (H0 - xi)^2 positive semidefinite in exact Gaussian-rational arithmetic for a rational R^2 below the bound; Pell pencil and n1 n2 n3 - 6 |
| 73 | original full run (v1.2.0) | Thm 5.1 | C | 40 random pencils, Im z > 0: nonzero eigenvalues of V R0 in the open lower half-plane for V PSD, non-real for V indefinite |  |
| 74 | original full run (v1.2.0) | Thm 5.1 | A | 12 singular Hermitian couplings: rank(V R0) = rank((V R0)^2), so the eigenvalue zero is semisimple |  |
| 75 | original full run (v1.2.0) | Thm 5.2, Cor 5.3 | C | Berstel sequence rotated by -i realised at z = i/2 with a positive definite coupling | levels ['5.1675067', '2.2224363e-61', '-5.1675067']; eigenvalues of V ['0.590744', '3.75904', '24.2752']; max relative error 1.37e-47 for n <= 80 |
| 76 | original full run (v1.2.0) | Thm 5.6 | C | PSD pencil for Q in 2 variables at z = (0.0 + 1.0j): F(n) = (-i)^|n| Q(n) | dimension 18, 63 coefficients, max relative error 3.45e-57, smallest eigenvalue of the V_j -4.72e-61 (exactly PSD by congruence), q = 4/3969 |
| 77 | original full run (v1.2.0) | Thm 5.6 | C | PSD pencil for Q in 3 variables at z = (0.3 + 0.25j): F(n) = (-i)^|n| Q(n) | dimension 36, 64 coefficients, max relative error 1.74e-57, smallest eigenvalue of the V_j -4.47e-61 (exactly PSD by congruence), q = 4/3969 |
| 78 | original full run (v1.2.0) | Thm 5.7 | C | Fixed PSD pencil at z = i: H0, V1, V2, a identical for k = 2, 3, 5; only b changes |  |
| 79 | original full run (v1.2.0) | Thm 5.7 | C | Exchange of probes at fixed z: (H0, V_j^T, z, conj b, conj a) gives the same array; V_j^T is PSD |  |
| 80 | original full run (v1.2.0) | Thm 5.2 | C | Theorem 5.2 with Gaussian-rational complex probes x, y, eigenvalues in both half-planes, Im z > 0 and Im z < 0 | max relative residual 1.53e-59 for 0 <= n <= 24 (n = 0 included) |
| 81 | original full run (v1.2.0) | Thm 5.10 | A | Pell array at z = 1/3 + i: Gaussian-rational Hermitian H0 (36 x 36), PSD V1, V2, F(n) = (-i)^|n| Q(n) exactly | 20 coefficients exact; largest entry of V1 has 306 digits |
| 82 | original full run (v1.2.0) | Thm 5.10 | A | fixed Gaussian-rational PSD pencil at z = i: H0, V1, V2, a identical for k = 1, 2, 3, 6; only b changes; F exact | dimension 16 |
| 83 | original full run (v1.2.0) | Thm 5.10 | A | Im z < 0: (conj H0, conj V_j, conj z, conj a, conj b) gives the conjugate array exactly; conj V_j is PSD |  |
| 84 | original full run (v1.2.0) | Thm 5.10 | A | exchange of probes at fixed z: (H0^T, V_j^T, z, conj b, conj a) gives the same array exactly |  |
| 85 | original full run (v1.2.0) | Ex 5.16 | A | one coupling, Jordan block of size 2: rational diagonal H0 and Gaussian-rational V >= 0 without doubling | dimension 2 = deg Q + 1 (minimal); W = J^-1 Y; levels ['13/63', '-41/63'] at z = -2/9 + 3i/7; c_n = (-i)^n (n^1 - 3) exactly for n < 30 and five energies, symmetriser 2 eta W |
| 86 | original full run (v1.2.0) | Ex 5.16 | A | one coupling, Jordan block of size 3: rational diagonal H0 and Gaussian-rational V >= 0 without doubling | dimension 3 = deg Q + 1 (minimal); W = J^-1 Y; levels ['67/63', '-2/9', '-95/63'] at z = -2/9 + 3i/7; c_n = (-i)^n (n^2 - 3) exactly for n < 30 and five energies, symmetriser 2 eta W |
| 87 | original full run (v1.2.0) | Ex 5.16 | A | one coupling, Jordan block of size 4: rational diagonal H0 and Gaussian-rational V >= 0 without doubling | dimension 4 = deg Q + 1 (minimal); W = J^-1 Y; levels ['67/63', '13/63', '-41/63', '-95/63'] at z = -2/9 + 3i/7; c_n = (-i)^n (n^3 - 3) exactly for n < 30 and five energies, symmetriser 2 eta W |
| 88 | original full run (v1.2.0) | Prop 5.15(a) | A | criterion of Proposition 5.15(a) detects irrational levels for the (1,1) staircase symmetriser of Theorem 5.5 | eigenvalues of i eta (W+W^T)^-1 (W-W^T) not all rational |
| 89 | original full run (v1.2.0) | Prop 5.15(b) | A | scalar H0 excluded: every staircase matrix M_j is non-diagonalisable | M_j (M_j - I) is nonzero, so M_j is not similar to a Hermitian matrix |
| 90 | original full run (v1.2.0) | Prop 6.1 | A | 24 sign-balanced pencils (12 definite, 12 indefinite direct sums), one to three couplings: F(n) = 0 exactly when no path of nonzero weight exists | 24/24 |
| 91 | original full run (v1.2.0) | Thm 7.2(a,c) | A | product of 2 one-variable polynomials: chain dimension equals the lower bound | D = 5 = sum (deg + 1); staircase dimension would be 12; phase-triangular symmetriser exact at q = 1/121 |
| 92 | original full run (v1.2.0) | Thm 7.2(a,c) | A | product of 3 one-variable polynomials: chain dimension equals the lower bound | D = 9 = sum (deg + 1); staircase dimension would be 72; phase-triangular symmetriser exact at q = 1/130 |
| 93 | original full run (v1.2.0) | Thm 7.2(a,c) | A | product of 4 one-variable polynomials: chain dimension equals the lower bound | D = 8 = sum (deg + 1); staircase dimension would be 64; phase-triangular symmetriser exact at q = 1/3 |
| 94 | original full run (v1.2.0) | Thm 7.2(a,c) | A | product of 3 one-variable polynomials: chain dimension equals the lower bound | D = 9 = sum (deg + 1); staircase dimension would be 45; phase-triangular symmetriser exact at q = 1/54 |
| 95 | original full run (v1.2.0) | Thm 7.2(b) | A | Pell array n1^2 - 2 n2^2 - 1: chain of dimension 7 (lower bound 6; staircase 18) | zeros on 40 x 30 orders [(1, 0), (3, 2), (17, 12)]; symmetriser exact at q = 1/4 |
| 96 | original full run (v1.2.0) | Thm 7.2(b) | A | Pell array: real symmetric pencil of dimension 14 at real energy (previously 36) | exact on 25 x 20 orders |
| 97 | original full run (v1.2.0) | Thm 7.2(b) | A | Pell array: Gaussian-rational Hermitian pencil with positive semidefinite couplings, dimension 14 (previously 36) | F(n) = (-i)^/n/ Q(n) exactly on 10 x 8 orders |
| 98 | original full run (v1.2.0) | Thm 7.2(b) | A | additively separable array in 3 variables: dimension at most the lower bound plus d - 1 | D = 10, lower bound 8 |
| 99 | original full run (v1.2.0) | Thm 7.2(b) | A | additively separable array in 4 variables: dimension at most the lower bound plus d - 1 | D = 13, lower bound 10 |
| 100 | original full run (v1.2.0) | Thm 7.2(d) | A | Pell: tensor-train chain realisation | unfolding ranks [1, 2, 1]; D = 7 (lower bound 6, staircase 18); symmetriser exact |
| 101 | original full run (v1.2.0) | Thm 7.2(d) | A | x^3 + y^3 - z^3: tensor-train chain realisation | unfolding ranks [1, 2, 2, 1]; D = 14 (lower bound 12, staircase 192); symmetriser exact |
| 102 | original full run (v1.2.0) | Thm 7.2(d) | A | Markov x^2 + y^2 + z^2 - 3xyz: tensor-train chain realisation | unfolding ranks [1, 3, 3, 1]; D = 15 (lower bound 9, staircase 81); symmetriser exact |
| 103 | original full run (v1.2.0) | Thm 7.2(d) | A | random sparse, degrees [2, 1, 1]: tensor-train chain realisation | unfolding ranks [1, 2, 2, 1]; D = 10 (lower bound 7, staircase 36); symmetriser exact |
| 104 | original full run (v1.2.0) | Thm 7.2(d) | A | random sparse, degrees [1, 1, 3, 2]: tensor-train chain realisation | unfolding ranks [1, 2, 3, 3, 1]; D = 21 (lower bound 11, staircase 192); symmetriser exact |
| 105 | original full run (v1.2.0) | Thm 7.2(d) | A | random sparse, degrees [3, 2, 2]: tensor-train chain realisation | unfolding ranks [1, 2, 2, 1]; D = 14 (lower bound 10, staircase 108); symmetriser exact |
| 106 | original full run (v1.2.0) | Thm 7.2(d) | A | random sparse, degrees [1, 1, 1, 2]: tensor-train chain realisation | unfolding ranks [1, 2, 3, 3, 1]; D = 17 (lower bound 9, staircase 96); symmetriser exact |
| 107 | original full run (v1.2.0) | Thm 7.2(d) | A | random sparse, degrees [1, 3]: tensor-train chain realisation | unfolding ranks [1, 2, 1]; D = 9 (lower bound 6, staircase 16); symmetriser exact |
| 108 | original full run (v1.2.0) | Cor 7.3(b) | A | parameter family with degrees [2, 2]: one fixed chain pencil, only y depends on the parameter | D = 12 < 2 prod(deg + 1) = 18; staircase 18; X_j, x and the symmetriser identical for six parameter values |
| 109 | original full run (v1.2.0) | Cor 7.3(b) | A | parameter family with degrees [1, 2, 1]: one fixed chain pencil, only y depends on the parameter | D = 20 < 2 prod(deg + 1) = 24; staircase 36; X_j, x and the symmetriser identical for six parameter values |
| 110 | original full run (v1.2.0) | Prop 7.4(b) | A | d copies of one coupling: F(n) = |W(n)| c_|n| for d = 2, 3 (indefinite resolvent) | exact on 5^d multi-indices; zeros of F correspond to zeros of the one-coupling sequence |
| 111 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 01: near-degenerate roots, eps = 1e-8 | zero set []; regime definite; accepted by the independent verifier |
| 112 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 02: near-degenerate roots, eps = 1e-16 | zero set []; regime definite; accepted by the independent verifier |
| 113 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 03: near-degenerate roots, eps = 1e-24 | zero set []; regime definite; accepted by the independent verifier |
| 114 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 04: sign-change bound attained, beta = (1,-6,15) | zero set [2, 4]; regime definite; accepted by the independent verifier |
| 115 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 05: close roots, weights of opposite sign | zero set [0]; regime definite; accepted by the independent verifier |
| 116 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 06: small nonzero weight 1e-30 | zero set []; regime definite; accepted by the independent verifier |
| 117 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 07: complex weights, Re and Im with different sign patterns | zero set []; regime definite; accepted by the independent verifier |
| 118 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 08: complex weights with common zeros | zero set [2, 4]; regime definite; accepted by the independent verifier |
| 119 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 09: negative definite resolvent | zero set []; regime definite; accepted by the independent verifier |
| 120 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 10: singular coupling | zero set []; regime definite; accepted by the independent verifier |
| 121 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 11: zero coupling (both classes vanish) | zero set ['all n >= 2 with n = 0 mod 2', 'all n >= 1 with n = 1 mod 2']; regime definite; accepted by the independent verifier |
| 122 | original full run (v1.2.0) | Thm 3.1(f) | B | certificate 12: odd class vanishes identically | zero set ['all n >= 1 with n = 1 mod 2']; regime definite; accepted by the independent verifier |
| 123 | original full run (v1.2.0) | Thm 4.8(d) | B | certificate 13: rank-one PSD coupling, indefinite resolvent | zero set [1, 'all n >= 2 with n = 0 mod 2', 'all n >= 3 with n = 1 mod 2']; regime semidefinite coupling; accepted by the independent verifier |
| 124 | original full run (v1.2.0) | Thm 4.8(d) | B | certificate 14: positive definite coupling, indefinite resolvent | zero set []; regime semidefinite coupling; accepted by the independent verifier |
| 125 | original full run (v1.2.0) | Thm 4.8(d) | B | certificate 15: Gaussian-rational PSD coupling, indefinite resolvent | zero set []; regime semidefinite coupling; accepted by the independent verifier |
| 126 | original full run (v1.2.0) | Prop 8.1 | B | algebraic certificate 01: Q(sqrt 2), zero at n = 3 | zero set [3]; verifier run as an isolated process, instance compared with a separate file |
| 127 | original full run (v1.2.0) | Prop 8.1 | B | algebraic certificate 02: Q(sqrt 5), sign-change bound attained | zero set [2, 4]; verifier run as an isolated process, instance compared with a separate file |
| 128 | original full run (v1.2.0) | Prop 8.1 | B | algebraic certificate 03: cubic field x^3 - 3x + 1, non-diagonal coupling | zero set []; verifier run as an isolated process, instance compared with a separate file |
| 129 | original full run (v1.2.0) | Thm 3.1(f) | B | true zero sets of the two adversarial instances found: n = 22 and n = 2 |  |
| 130 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: one zero removed from a component |  |
| 131 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: final zero set replaced by the empty set |  |
| 132 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: a parity class deleted |  |
| 133 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: class zero list emptied |  |
| 134 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: false sign pattern |  |
| 135 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: exceptional orders omitted |  |
| 136 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: shortened sign list hiding the zero at n = 22 |  |
| 137 | original full run (v1.2.0) | Thm 3.1(f) | B | forged certificate rejected: location bound understated at A = 1, hiding the zero at n = 2 |  |
| 138 | revision verifier rerun | Prop 8.2 | B | genuine certificates accepted (15 rational, 3 algebraic) | 18/18 accepted; expected zero sets reproduced |
| 139 | revision verifier rerun | Prop 8.1 | B | algebraic data outside the totally definite class are refused by the generator | Q(sqrt 2) with an embedding that makes the resolvent indefinite |
| 140 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: missing roots | 1/1 rejected |
| 141 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong intervals | 1/1 rejected |
| 142 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: overlapping intervals | 1/1 rejected |
| 143 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong minimal polynomial | 1/1 rejected |
| 144 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong recurrence coefficient | 1/1 rejected |
| 145 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong weight sign | 1/1 rejected |
| 146 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: missing weight sign | 1/1 rejected |
| 147 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: fake eventual vanishing | 1/1 rejected |
| 148 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: missing parity class | 1/1 rejected |
| 149 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: missing imaginary component | 1/1 rejected |
| 150 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: missing exceptional orders | 1/1 rejected |
| 151 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong upper bound | 1/1 rejected |
| 152 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong lower bound | 1/1 rejected |
| 153 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: truncated zero set | 1/1 rejected |
| 154 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: added fake zero | 1/1 rejected |
| 155 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: hidden real zero | 2/2 rejected |
| 156 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong input matrix | 2/2 rejected |
| 157 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: corrupted metadata | 3/3 rejected |
| 158 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: duplicate JSON keys | 1/1 rejected |
| 159 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: invalid rationals | 5/5 rejected |
| 160 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: zero denominator | 1/1 rejected |
| 161 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: wrong dimension | 2/2 rejected |
| 162 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: non-Hermitian definite coupling | 1/1 rejected |
| 163 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: reducible field polynomial | 1/1 rejected |
| 164 | revision verifier rerun | Prop 8.2 | B | forged certificates rejected: zero-degree exponential component | 1/1 rejected |
| 165 | revision verifier rerun | Prop 8.2 | B | mutation testing: no mutated certificate accepted with a different zero set or instance | 720 mutants; 642 rejected; 78 accepted with unchanged claims (weakened but valid bounds or untouched text); 0 false acceptances |
| 166 | revision verifier rerun | Prop 8.2 | B | property-based testing: 40 random instances certified, accepted and consistent with direct evaluation to n = 60 | definite resolvents and semidefinite couplings with indefinite resolvent |
| 167 | revision verifier rerun | Prop 8.2 | B | malformed and inconsistent inputs, including resource limits (27 cases) | 25 rejected, 2 resource-limited; none accepted; separate from the 34 forged certificates |
| 168 | revision verifier rerun | Prop 8.2 | B | additional genuine edge certificates accepted (3 cases) | 3/3 accepted: an identically vanishing parity class, a purely irrational algebraic sequence, and complex probes with vanishing real part; zero sets [['all n >= 1 with n = 1 mod 2'], [3], []] |
| 169 | revision verifier rerun | Prop 8.2 | B | non-Hermitian coupling in definite regime: both implementations refuse |  |
| 170 | revision verifier rerun | Prop 8.2 | B | reducible number-field polynomial: both implementations refuse |  |
| 171 | revision verifier rerun | Prop 8.1 | B | exact irreducibility: linear, quadratic, cubic, quartic and rational coefficients |  |
| 172 | revision verifier rerun | Prop 8.2 | B | resource budget distinguished from invalidity; unlimited replay |  |
| 173 | revision verifier rerun | Prop 8.2 | B | irreducibility work budget distinguished from invalidity |  |
| 174 | revision verifier rerun | Prop 8.2 | B | 5001-digit exact rational certificate accepted |  |
| 175 | revision verifier rerun | Prop 8.1 | B | near-zero conjugate separation beyond 400 bisections |  |
| 176 | revision verifier rerun | Thm 3.1(f) | B | near-coincident characteristic roots separated exactly |  |
| 177 | revision verifier rerun | Prop 8.2 | B | line coverage measurement (diagnostic, not a soundness proof) | 546 of 553 executable lines (98.7 %), command-line block excluded |
| 178 | original full run (v1.2.0) | Sec 8.4 | A | benchmark table written (17 families, 2 to 9 blocks) | results/benchmarks.csv; exact q values ordered q(5.5) <= q(5.8) < q* |
| 179 | original full run (v1.2.0) | Sec 8.4 | B | condition numbers in the benchmark table | 29 certified enclosures (exact LDL^T and rational Rayleigh quotients), relative width below 1e-5; the reported value is the upper end |