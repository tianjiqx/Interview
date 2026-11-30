# 动态规划：从状态定义推出转移

动态规划适合存在重复子问题、能用较小状态推出较大状态的问题。先定义 `dp` 的**确切含义**，再从「最后一步做了什么」推转移式；初值、遍历顺序和答案位置都由这个定义决定。已有的[动态规划笔记](dp.md)记录了更多题型与推导。

## 四步检查

1. **状态**：`dp[i]` 或 `dp[i][j]` 表示前 `i` 个元素、以 `i` 结尾，还是区间 `[i,j]`？这三种定义不能混用。
2. **转移**：枚举最后一步的互斥选择，确认覆盖全部合法方案。
3. **初值**：空前缀、单元素、无解状态各是什么？例如方案数的空方案常是 `1`，最小代价的不可达状态可用哨兵值。
4. **顺序**：计算当前状态时依赖的状态必须已经算出；压缩空间后也要保持这一点。

## 例题：198 打家劫舍

**难度：中等**

[题面](https://leetcode.cn/problems/house-robber/)。令 `dp[i]` 为**前 `i` 间房屋**能获得的最大金额。最后一间不偷，结果是 `dp[i-1]`；偷最后一间，则前一间不能偷，结果是 `dp[i-2] + nums[i-1]`。因此：

`dp[i] = max(dp[i-1], dp[i-2] + nums[i-1])`，初值 `dp[0]=0`、`dp[1]=nums[0]`。

```java
class Solution {
    public int rob(int[] nums) {
        int prev2 = 0; // dp[0]
        int prev1 = 0; // 上一轮的 dp[i-1]
        for (int value : nums) {
            int current = Math.max(prev1, prev2 + value);
            prev2 = prev1;
            prev1 = current;
        }
        return prev1;
    }
}
```

`[2,7,9,3,1]` 得到 `12`，`[2,1,1,2]` 得到 `4`。每轮只依赖前两个状态，因此时间 `O(n)`、额外空间 `O(1)`。代码以 `prev1=0` 开始，也自然处理空数组。

## 例题：1143 最长公共子序列

**难度：中等**

[题面](https://leetcode.cn/problems/longest-common-subsequence/)。定义 `dp[i][j]` 为 `text1` 的前 `i` 个字符与 `text2` 的前 `j` 个字符的 LCS 长度，**不要求末尾字符一定被选中**。若两个末尾字符相等，可在 `dp[i-1][j-1]` 后接上这个字符；否则至少有一个末尾字符不在共同子序列中，取 `max(dp[i-1][j], dp[i][j-1])`。

```java
class Solution {
    public int longestCommonSubsequence(String text1, String text2) {
        int m = text1.length(), n = text2.length();
        int[][] dp = new int[m + 1][n + 1]; // 空前缀对应第 0 行/列
        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (text1.charAt(i - 1) == text2.charAt(j - 1)) {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                } else {
                    dp[i][j] = Math.max(dp[i - 1][j], dp[i][j - 1]);
                }
            }
        }
        return dp[m][n];
    }
}
```

时间 `O(mn)`、空间 `O(mn)`。`("abcde","ace") → 3`，任一字符串为空时返回 `0`。先能清楚解释二维状态，再考虑滚动数组；空间优化不能改变转移所依赖的「上一行」语义。

## 递进练习

| 题目 | 状态定义的重点 | 自检问题 |
| --- | --- | --- |
| [70 爬楼梯](https://leetcode.cn/problems/climbing-stairs/)（简单） · [详解](题解/070.md) | 到第 `i` 级的方案数。 | `dp[0]` 为何可设为 `1`？ |
| [198 打家劫舍](https://leetcode.cn/problems/house-robber/)（中等） · [详解](题解/198.md) | 前 `i` 间房屋的最大值。 | 为什么不是每次选金额更大的相邻房屋？ |
| [322 零钱兑换](https://leetcode.cn/problems/coin-change/)（中等） · [详解](题解/322.md) | 凑成金额 `a` 的最少硬币数。 | 不可达状态用什么表示，如何避免 `MAX_VALUE + 1` 溢出？ |
| [300 最长递增子序列](https://leetcode.cn/problems/longest-increasing-subsequence/)（中等） · [详解](题解/300.md) | `dp[i]` 为**以 `i` 结尾**的 LIS 长度。 | 答案为何是所有 `dp[i]` 的最大值？ |
| [1143 最长公共子序列](https://leetcode.cn/problems/longest-common-subsequence/)（中等） · [详解](题解/1143.md) | 两个前缀的最优值。 | 子序列与子串的区别是什么？ |
| [72 编辑距离](https://leetcode.cn/problems/edit-distance/)（中等） · [详解](题解/072.md) | 两个前缀之间的最少操作数。 | 空串到长度 `j` 的串需要几步？ |
| [516 最长回文子序列](https://leetcode.cn/problems/longest-palindromic-subsequence/)（中等） · [详解](题解/516.md) | 区间 `[i,j]` 的最优值。 | 为什么 `i` 要从右向左遍历？ |

**迁移检查**：说出 [55 跳跃游戏](https://leetcode.cn/problems/jump-game/) 的最远可达位置贪心法，与动态规划「每个位置是否可达」的状态法分别保留了什么信息。若一个简化状态足以回答问题，就不必维护完整的 `dp` 数组。
