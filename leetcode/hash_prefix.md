# 哈希表与前缀和

## 先判断要保存什么

| 题目证据 | 保存的状态 | 为什么有效 |
| --- | --- | --- |
| 需要在前面出现过的元素中找配对 | `值 → 下标/次数` | 当前值确定后，补数唯一；查表代替回头扫描。 |
| 多个元素需要按等价关系分组 | `规范化键 → 一组元素` | 同一组必须得到同一个键；不同组不应碰撞。 |
| 连续区间的和 | `prefix[i] = nums[0..i)` | `sum(nums[l..r]) = prefix[r+1] - prefix[l]`。 |
| 统计和为 `k` 的连续区间 | `前缀和 → 此前出现次数` | 当前前缀为 `s` 时，之前每个 `s-k` 都对应一个合法起点。 |

哈希表平均查询/插入为 `O(1)`，最坏性能依赖哈希实现与输入。前缀和并不要求元素非负；滑动窗口依靠的和的单调性则通常要求正数或其他可证明的约束。

## 例题：560 和为 K 的子数组

**难度：中等**

[题面](https://leetcode.cn/problems/subarray-sum-equals-k/)。`nums = [1,-1,1]`、`k = 1` 时，合法区间有 `[0,0]`、`[0,2]`、`[2,2]`，共 3 个。

定义 `s` 为当前已扫描元素的前缀和。对于以当前位置结尾的区间，若其和为 `k`，起点之前的前缀和必须是 `s-k`。哈希表只记录**当前位置之前**的前缀和次数；先查询再登记当前前缀，可避免把空区间算进去。初始 `0 → 1` 表示尚未取任何元素的空前缀。

| 读入后 | `s` | 查询 `s-k` | 新增区间数 | 记录后的前缀次数 |
| --- | ---: | ---: | ---: | --- |
| 初始 | 0 | — | — | `{0:1}` |
| `1` | 1 | 0 | 1 | `{0:1, 1:1}` |
| `-1` | 0 | -1 | 0 | `{0:2, 1:1}` |
| `1` | 1 | 0 | 2 | `{0:2, 1:2}` |

```java
import java.util.HashMap;
import java.util.Map;

class Solution {
    public int subarraySum(int[] nums, int k) {
        Map<Integer, Integer> count = new HashMap<>();
        count.put(0, 1);
        int prefix = 0;
        int answer = 0;
        for (int value : nums) {
            prefix += value;
            answer += count.getOrDefault(prefix - k, 0);
            count.put(prefix, count.getOrDefault(prefix, 0) + 1);
        }
        return answer;
    }
}
```

时间 `O(n)`，额外空间 `O(n)`。若题目只问是否存在，可以存集合；若问最长长度，通常存**最早下标**；若问区间个数，必须存**出现次数**。先确认结果类型，再决定哈希值是什么。

## 递进练习

| 题目 | 本题要练的决定 | 完成后自问 |
| --- | --- | --- |
| [1 两数之和](https://leetcode.cn/problems/two-sum/)（简单） · [详解](题解/001.md) | `target - nums[i]` 查表；查后再记录，避免用同一个元素两次。 | 返回值为何是下标而不是元素？ |
| [49 字母异位词分组](https://leetcode.cn/problems/group-anagrams/)（中等） · [详解](题解/049.md) | 排序后的字符串或字符计数向量作为规范化键。 | 两种键的时间和空间代价如何比较？ |
| [128 最长连续序列](https://leetcode.cn/problems/longest-consecutive-sequence/)（中等） · [详解](题解/128.md) | 只从没有前驱 `x-1` 的值开始扩展。 | 为什么不会重复扫描整条序列？ |
| [303 区域和检索](https://leetcode.cn/problems/range-sum-query-immutable/)（简单） · [详解](题解/303.md) | 建 `n+1` 长度前缀数组，统一处理 `left=0`。 | 为什么区间右端要用 `right+1`？ |
| [560 和为 K 的子数组](https://leetcode.cn/problems/subarray-sum-equals-k/)（中等） · [详解](题解/560.md) | 从「两个前缀的差」推出计数哈希表。 | `0 → 1` 和先查后存各解决什么？ |
| [525 连续数组](https://leetcode.cn/problems/contiguous-array/)（中等） · [详解](题解/525.md) | 把 `0` 看成 `-1`，寻找相同前缀和的最远距离。 | 为什么存最早下标，而不是次数？ |
| [974 和可被 K 整除的子数组](https://leetcode.cn/problems/subarray-sums-divisible-by-k/)（中等） · [详解](题解/974.md) | 相同余数的两个前缀之差可整除 `k`。 | Java 对负数取余时怎样规范到 `[0,k)`？ |

**复盘反例**：`[1,-1,1]` 上按窗口和大小移动左右边界会漏解。用这个例子先证明方法前提，再写代码。
