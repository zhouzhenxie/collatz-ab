// Adapter for the published grids. Queries precisely the predicate the
// traversals use. No image, contraction, closure or rounding is done here.
#define AUDIT
#include "support.cpp"
static_assert((BITS == 18 || BITS == 19) && DEPTH == 3);
int main() {
    build();
    const int bound = 8 * (1 << BITS);
    std::printf("grid %d\n", BITS);
    for (int d=0; d<=3; ++d)
        for (int p=0; p<=6; ++p)
            for (int n=0; n<=7; ++n) {
                std::printf("state %d %d %d\n", d, p, n);
                const auto &m = mask[d][p][n];
                int first = 0;
                bool inside = false;
                for (int i=-bound; i<bound; ++i) {
                    const bool marked = m.has(i);
                    if (marked && !inside) first = i;
                    if (!marked && inside) std::printf("%d %d\n", first, i);
                    inside = marked;
                }
                if (inside) std::printf("%d %d\n", first, bound);
            }
    std::puts("end");
    return std::fflush(stdout) != 0;
}
