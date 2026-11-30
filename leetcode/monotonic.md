# 单调栈与单调队列

## 两个问题，两种容器

**下一个更大元素**：扫描到新值时，它可能回答前面多个位置的问题。栈中保存尚未得到答案的**下标**；从栈底到栈顶对应值单调不增。每个下标入栈、出栈各一次，合计 `O(n)`。

**固定窗口最大值**：需要同时淘汰过期下标和不可能再当最大值的较小下标。双端队列从队首到队尾对应值单调不增；队首就是当前窗口最大值的下标。

二者都要先明确相等元素如何处理。739 题问「更高」，相等温度不能回答旧下标，所以只在 `current > old` 时弹出。239 题保留较新的相等最大值即可，因此队尾值 `<= current` 时可以弹出。

## 例题：739 每日温度

**难度：中等**

[题面](https://leetcode.cn/problems/daily-temperatures/)。`[73,73,74]` 的答案是 `[2,1,0]`。读到第二个 `73` 时，第一个 `73` 仍要等待；读到 `74` 时依次回答两天。

```java
import java.util.ArrayDeque;
import java.util.Deque;

class Solution {
    public int[] dailyTemperatures(int[] temperatures) {
        int[] answer = new int[temperatures.length];
        Deque<Integer> waiting = new ArrayDeque<>();
        for (int i = 0; i < temperatures.length; i++) {
            while (!waiting.isEmpty()
                    && temperatures[i] > temperatures[waiting.peekLast()]) {
                int day = waiting.removeLast();
                answer[day] = i - day;
            }
            waiting.addLast(i);
        }
        return answer;
    }
}
```

循环不变量：栈内下标尚无更高温度，且对应温度从栈底到栈顶不增。时间 `O(n)`，额外空间 `O(n)`。扫描结束仍在栈内的下标没有答案，数组初值 `0` 正好符合题意。

## 例题：239 滑动窗口最大值

**难度：困难**

[题面](https://leetcode.cn/problems/sliding-window-maximum/)。队列存下标，顺序是：移除窗口左侧过期下标 → 移除队尾不可能胜出的下标 → 加入当前下标 → 窗口形成后读取队首。

```java
import java.util.ArrayDeque;
import java.util.Deque;

class Solution {
    public int[] maxSlidingWindow(int[] nums, int k) {
        int[] answer = new int[nums.length - k + 1];
        Deque<Integer> candidates = new ArrayDeque<>();
        for (int i = 0; i < nums.length; i++) {
            while (!candidates.isEmpty() && candidates.peekFirst() <= i - k) {
                candidates.removeFirst();
            }
            while (!candidates.isEmpty() && nums[candidates.peekLast()] <= nums[i]) {
                candidates.removeLast();
            }
            candidates.addLast(i);
            if (i >= k - 1) {
                answer[i - k + 1] = nums[candidates.peekFirst()];
            }
        }
        return answer;
    }
}
```

题目保证 `1 <= k <= nums.length`。两个 `while` 看似嵌套在循环里，但每个下标最多加入一次、移除一次，整体时间 `O(n)`；队列空间 `O(k)`。

## 递进练习

| 题目 | 重点 | 自检用例 |
| --- | --- | --- |
| [20 有效的括号](https://leetcode.cn/problems/valid-parentheses/)（简单） · [详解](题解/020.md) | 普通栈：后开的括号先关闭；对比「单调」栈的额外顺序约束。 | `([)]` 必须失败。 |
| [496 下一个更大元素 I](https://leetcode.cn/problems/next-greater-element-i/)（简单） · [详解](题解/496.md) | 从右向左维护更大值，或从左向右为旧元素填答案。 | `[2,4]` 在 `[1,2,3,4]` 中对应 `[3,-1]`。 |
| [739 每日温度](https://leetcode.cn/problems/daily-temperatures/)（中等） · [详解](题解/739.md) | 保存下标以计算距离；严格大于。 | `[73,73,74] → [2,1,0]`。 |
| [84 柱状图中最大的矩形](https://leetcode.cn/problems/largest-rectangle-in-histogram/)（困难） · [详解](题解/084.md) | 当前高度更低时，弹出柱子的左右边界已确定。 | `[2,1,2] → 3`。 |
| [239 滑动窗口最大值](https://leetcode.cn/problems/sliding-window-maximum/)（困难） · [详解](题解/239.md) | 队首过期、队尾淘汰；相等值保留较新者。 | `[1,3,3,2]`、`k=2` → `[3,3,3]`。 |
| [42 接雨水](https://leetcode.cn/problems/trapping-rain-water/)（困难） · [详解](题解/042.md) | 对比单调栈与[双指针笔记](double_ptr.md#leetcode-42-接雨水trapping-rain-water)的左右最大值法。 | `[2,0,2] → 2`。 |
