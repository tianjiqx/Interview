# 滑动窗口：连续区间与可收缩条件

滑动窗口维护一个连续区间 `[left,right]`。动手前先回答：窗口里记录什么状态？哪些条件下右端扩张后可以安全收缩左端？答案是在扩张前、满足条件时，还是收缩后更新？

| 目标 | 窗口状态 | 何时收缩 | 何时更新答案 |
| --- | --- | --- | --- |
| 最短且和至少为 `target`（[209](https://leetcode.cn/problems/minimum-size-subarray-sum/)（中等） · [详解](题解/209.md)） | 正数数组的窗口和 | 和已达标时，尝试缩小 | 每次收缩前。 |
| 最长且没有重复字符（[3](https://leetcode.cn/problems/longest-substring-without-repeating-characters/)（中等） · [详解](题解/003.md)） | 字符最后出现位置 | 新字符与窗口内旧字符重复时，左端跳过旧字符 | 每次修正左端后。 |
| 最短且覆盖目标字符（[76](https://leetcode.cn/problems/minimum-window-substring/)（困难） · [详解](题解/076.md)） | 每种字符的需求与满足情况 | 所有需求已满足时，尝试缩小 | 每次收缩前。 |

## 例题：3 无重复字符的最长子串

**难度：中等**

读到字符 `c` 时，若它上次出现位置 `last[c]` 仍在当前窗口内，左边界至少要移动到 `last[c]+1`。左边界**只能右移**：`abba` 读到最后一个 `a` 时，旧 `a` 的下标 0 已在窗口外，不能把 `left` 从 2 拉回 1。

```java
import java.util.HashMap;
import java.util.Map;

class Solution {
    public int lengthOfLongestSubstring(String s) {
        Map<Character, Integer> last = new HashMap<>();
        int left = 0, best = 0;
        for (int right = 0; right < s.length(); right++) {
            char c = s.charAt(right);
            if (last.containsKey(c)) {
                left = Math.max(left, last.get(c) + 1);
            }
            last.put(c, right);
            best = Math.max(best, right - left + 1);
        }
        return best;
    }
}
```

循环不变量：每轮更新 `left` 后，窗口内没有重复字符。每个位置只处理一次，时间 `O(n)`，哈希表额外空间 `O(min(n, 字符集大小))`。

## 窗口何时失效

[560 和为 K 的子数组](https://leetcode.cn/problems/subarray-sum-equals-k/) 允许负数，`[1,-1,1]` 中扩张窗口可能让和下降，收缩窗口可能让和上升。「和大就收缩」不能保证找到所有答案；此题见[前缀和 + 哈希](hash_prefix.md)。对 209 题，数组中的数为正，才有可用于缩短窗口的单调关系。

## 递进练习

| 题目 | 需要维护的状态 | 自检问题 |
| --- | --- | --- |
| [209 长度最小的子数组](https://leetcode.cn/problems/minimum-size-subarray-sum/)（中等） · [详解](题解/209.md) | 窗口和；达标就收缩。 | 没有合法区间时返回什么？ |
| [3 无重复字符的最长子串](https://leetcode.cn/problems/longest-substring-without-repeating-characters/)（中等） · [详解](题解/003.md) | 最后出现下标。 | `abba` 为什么不能把左端拉回？ |
| [438 找到字符串中所有字母异位词](https://leetcode.cn/problems/find-all-anagrams-in-a-string/)（中等） · [详解](题解/438.md) | 固定长度窗口中的字符频次。 | 窗口长度为何必须等于模式串长度？ |
| [567 字符串的排列](https://leetcode.cn/problems/permutation-in-string/)（中等） · [详解](题解/567.md) | 与 438 相同的固定窗口状态。 | 只问是否存在时能否提前返回？ |
| [76 最小覆盖子串](https://leetcode.cn/problems/minimum-window-substring/)（困难） · [详解](题解/076.md) | 需求字符频次和已满足的种类数。 | 非需求字符可以出现在答案里吗？ |
| [239 滑动窗口最大值](https://leetcode.cn/problems/sliding-window-maximum/)（困难） · [详解](题解/239.md) | 固定窗口 + 单调队列，见[单调队列专题](monotonic.md)。 | 为什么普通窗口和无法维护最大值？ |
