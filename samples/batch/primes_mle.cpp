// Memory Limit Exceeded: correct answer, but first fills a 200 MB array (the limit is 64 MB).
#include <bits/stdc++.h>
using namespace std;

int32_t main() {
    cin.tie(0); ios::sync_with_stdio(0);
    vector<int> waste(50000000, 1);          // 200 MB, every page touched
    int n;
    cin >> n;
    for (int d = 2; d * d <= n; d++)
        if (n % d == 0) {
            cout << d << ' ' << n / d << '\n';
            return waste[0] - 1;
        }
    cout << "prime\n";
    return waste[0] - 1;
}
