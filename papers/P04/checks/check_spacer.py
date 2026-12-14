"""Rational checks of the constants for the spacer estimate. Python 3."""
from fractions import Fraction as F

q0=4096
R=F(595,100)
assert 2**1584 < 3**1000 < 2**1585
rho0,rho1=F(1584,1000),F(1585,1000)
for E,J in ((6,4),(7,5)):
    assert F(1056,1000)<=rho0*J/E<rho1*J/E<F(1133,1000)
lam=(6+F(14,q0))*F(1133,1000)/R
assert 8*lam > 9+F(1,q0)
shell=3*(lam**2-1)
assert shell < F(93,100)
# lg(4(q+1)3^(5L)) <= 3+lg(q)+7.925L <= 9h.
assert 3+12<=9*12 and 5*rho1<9
assert F(93,100)*1011<1000
# The one-variable count includes one extra possible point per family.
assert R*q0/8>3000
line=3*(6*F(1134,1000)/R-1+F(1,3000))
assert line<F(45,100)
assert (6-R)*F(56,1000)>F(2,1000)
assert (6-R-F(4,100))*q0-5*rho1 > 33
print('Dilation:',lam)
print('Plane and line row ratios bounded by',shell,'and',line)
print('Remaining margin exceeds 33D before lower-order losses.')
