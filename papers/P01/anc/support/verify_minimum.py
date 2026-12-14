"""Build all length-17 input classes from their suffixes using inverse maps."""
def classes(length):
    if length == 0:
        yield 0, 1
        return
    for x, d in classes(length-1):
        for p, b, e in ((81,65,64), (243,211,128)):
            yield ((e*x-b)*pow(p,-1,d*e)) % (d*e), d*e

if not __debug__:
    raise ValueError('Assertions must be enabled')
all_minima=[x or d for x,d in classes(17)]
m=min(all_minima)
assert len(all_minima)==2**17
assert m==22265218824390426280160580303 > 28*2**89
print('Length-17 words',len(all_minima),'minimum',m)
