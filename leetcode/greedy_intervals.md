# 贪心与区间

贪心的关键不是「每次选看起来最好的」，而是证明这次选择可以出现在某个最优解中。常用证明是**交换论证**：把最优解的首个选择换成当前贪心选择，若答案不会变差，就能逐步推进。

## 先分清两类区间题

| 任务 | 排序依据 | 扫描时保留什么 |
| --- | --- | --- |
| 合并相交区间 | 左端点升序 | 当前合并区间的右端点；能接上就取更大的右端点。 |
| 选最多个互不重叠区间 | 右端点升序 | 上一个已选区间的右端点；选结束最早的合法区间。 |

区间端点是否允许相接要看题意。LeetCode 435 中 `[1,2]` 与 `[2,3]` 不重叠，可以同时保留，所以判断条件是 `start >= lastEnd`。

## 例题：435 无重叠区间

**难度：中等**

[题面](https://leetcode.cn/problems/non-overlapping-intervals/)。删除最少，等价于保留最多。按结束位置从小到大排序，依次保留与已选区间不冲突的下一个区间。

```java
import java.util.Arrays;

class Solution {
    public int eraseOverlapIntervals(int[][] intervals) {
        Arrays.sort(intervals, (a, b) -> Integer.compare(a[1], b[1]));
        int kept = 0;
        int lastEnd = Integer.MIN_VALUE;
        for (int[] interval : intervals) {
            if (interval[0] >= lastEnd) {
                kept++;
                lastEnd = interval[1];
            }
        }
        return intervals.length - kept;
    }
}
```

**为什么正确**：设当前可选区间中结束最早的是 `g`，某个最优方案首选 `o`。用 `g` 替换 `o` 后，`g` 结束得不晚，原方案后续区间仍可接在 `g` 后；保留区间数不减少。重复交换，得到贪心方案。排序耗时 `O(n log n)`，扫描 `O(n)`；额外空间依赖 Java 排序实现，此处不要声称严格 `O(1)`。

对比 [56 合并区间](https://leetcode.cn/problems/merge-intervals/)：排序应按开始位置，因为要把相邻且有交集的区间聚到一起；这时维护的是合并区间 `[start, maxEnd]`，目标并非选择最多个区间。

## 其他贪心模式

- **按覆盖范围推进**：[55 跳跃游戏](https://leetcode.cn/problems/jump-game/) 只需维护当前能到达的最远下标；[45 跳跃游戏 II](https://leetcode.cn/problems/jump-game-ii/) 在当前步可到达范围内，统计下一步能到达的最远下标。45 题保证最后一个位置可达。
- **按资源排序并匹配**：[455 分发饼干](https://leetcode.cn/problems/assign-cookies/) 排序胃口和饼干尺寸，先满足胃口最小的孩子；说明为什么大饼干不必优先给小胃口。
- **按末端选择**：[452 用最少数量的箭引爆气球](https://leetcode.cn/problems/minimum-number-of-arrows-to-burst-balloons/) 与 435 很像，但端点相接的气球可由同一支箭穿过，冲突判断要按题意改变。
- **检查全局可行性**：[134 加油站](https://leetcode.cn/problems/gas-station/) 总油量不足必定无解；当某段累计油量为负时，为什么这段内任一点都不能作为起点？

## 递进练习

| 题目 | 先写出的判断 | 反例或边界 |
| --- | --- | --- |
| [56 合并区间](https://leetcode.cn/problems/merge-intervals/)（中等） · [详解](题解/056.md) | 下一段的起点 `<=` 当前右端点就合并。 | `[1,4],[4,5]` 应合并。 |
| [57 插入区间](https://leetcode.cn/problems/insert-interval/)（中等） · [详解](题解/057.md) | 分成插入前、不相交的插入后、与新区间相交三段。 | 新区间覆盖所有旧区间。 |
| [435 无重叠区间](https://leetcode.cn/problems/non-overlapping-intervals/)（中等） · [详解](题解/435.md) | 按右端点排序并保留最多区间。 | `[1,2],[2,3],[1,3] → 1`。 |
| [452 最少数量的箭](https://leetcode.cn/problems/minimum-number-of-arrows-to-burst-balloons/)（中等） · [详解](题解/452.md) | 按右端点排序；下一段起点 `>` 当前可射位置才需新箭。 | `[1,2],[2,3]` 只需 1 支箭。 |
| [55 跳跃游戏](https://leetcode.cn/problems/jump-game/)（中等） · [详解](题解/055.md) | 当前下标必须在已知最远可达范围内。 | `[3,2,1,0,4]` 不可达。 |
| [45 跳跃游戏 II](https://leetcode.cn/problems/jump-game-ii/)（中等） · [详解](题解/045.md) | 跨过当前层边界时步数加一。 | `[2,3,1,1,4] → 2`。 |

做完每题，写一句交换论证或不变量；找不到证明时先构造反例，不要仅凭样例判断贪心可用。
