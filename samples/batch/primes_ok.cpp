// Accepted (problem 3-1 Is It Prime?): trial division up to sqrt(N); print the smallest divisor and N / d, or prime.
#include <bits/stdc++.h>
using namespace std;

int32_t main() {
    cin.tie(0); ios::sync_with_stdio(0);
    int n;
    cin >> n;
    for (int d = 2; d * d <= n; d++)
        if (n % d == 0) {
            cout << d << ' ' << n / d << '\n';
            return 0;
        }
    cout << "prime\n";
    return 0;
}
