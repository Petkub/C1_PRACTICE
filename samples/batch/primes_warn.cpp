// Accepted, but g++ -Wall warns: an unused variable and a variable that may be used uninitialized.
#include <bits/stdc++.h>
using namespace std;

int32_t main() {
    cin.tie(0); ios::sync_with_stdio(0);
    int n, unused;
    int maybe;
    cin >> n;
    if (n > 100) maybe = n;
    if (n > 2000000) n = maybe;
    for (int d = 2; d * d <= n; d++)
        if (n % d == 0) {
            cout << d << ' ' << n / d << '\n';
            return 0;
        }
    cout << "prime\n";
    return 0;
}
