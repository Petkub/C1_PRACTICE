// Wrong Answer: off by one, stops before d * d == N, so a square of a prime (1369 = 37 * 37, sample 5) is called prime.
#include <bits/stdc++.h>
using namespace std;

int32_t main() {
    cin.tie(0); ios::sync_with_stdio(0);
    int n;
    cin >> n;
    for (int d = 2; d * d < n; d++)
        if (n % d == 0) {
            cout << d << ' ' << n / d << '\n';
            return 0;
        }
    cout << "prime\n";
    return 0;
}
