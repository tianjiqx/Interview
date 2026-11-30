# 回溯：枚举一棵选择树

回溯适合「列出所有满足条件的方案」。先定义一条递归路径代表什么，再明确候选范围、完成条件和撤销操作。不要只背模板；**组合、排列、子集的候选范围不同**。

| 问题 | 路径含义 | 下一层候选 | 去重或结束 |
| --- | --- | --- | --- |
| 子集 | 已选元素 | 当前下标之后 | 每个节点都是一个答案。 |
| 组合 | 已选元素，不考虑顺序 | 从 `start` 向后 | 长度/目标和满足时记录。 |
| 排列 | 已确定顺序的前缀 | 所有尚未使用的元素 | `used[]` 标记已在路径中的元素。 |
| 网格搜索 | 当前路径上的格子 | 相邻且未在本路径使用的格子 | 返回前撤销访问标记。 |

## 例题：39 组合总和

**难度：中等**

[题面](https://leetcode.cn/problems/combination-sum/)。`candidates=[2,3,6,7]`、`target=7`，答案是 `[[2,2,3],[7]]`（输出顺序不限）。同一数字可重复选，但不同顺序不算新组合。

令 `start` 为本层可选的最小下标。选中 `candidates[i]` 后，下一层仍从 `i` 开始，允许重复选；不从 `0` 开始，避免把 `[2,2,3]` 和 `[3,2,2]` 都列出来。题目保证候选值互不相同且为正数，因此 `remaining < 0` 可剪枝，结果不会因无限重复选择而停不下来。

```java
import java.util.ArrayList;
import java.util.List;

class Solution {
    public List<List<Integer>> combinationSum(int[] candidates, int target) {
        List<List<Integer>> answer = new ArrayList<>();
        dfs(candidates, 0, target, new ArrayList<>(), answer);
        return answer;
    }

    private void dfs(int[] candidates, int start, int remaining,
                     List<Integer> path, List<List<Integer>> answer) {
        if (remaining == 0) {
            answer.add(new ArrayList<>(path)); // 保存快照，不能保存可变 path 本身
            return;
        }
        for (int i = start; i < candidates.length; i++) {
            if (candidates[i] > remaining) {
                continue;
            }
            path.add(candidates[i]);
            dfs(candidates, i, remaining - candidates[i], path, answer);
            path.remove(path.size() - 1); // 撤销本次选择
        }
    }
}
```

**正确性检查**：每条路径下标不下降，因此同一多重集合只有一种生成顺序；每个候选下标又允许被反复选，故不会漏掉合法组合。复杂度与输出规模、目标值和候选值有关，不能简单声称为 `O(2^n)`；递归深度至多约为 `target / min(candidates)`，再加上保存答案的空间。

## 对比：子集与排列

子集 `[1,2]` 有 `[]、[1]、[2]、[1,2]`。访问到一个递归节点就记录当前路径，随后从 `start` 向后选。排列 `[1,2]` 则有 `[1,2]、[2,1]`，每层都查看所有元素，靠 `used[]` 排除已选元素；只在路径长度达到 `n` 时记录。

遇到输入有重复值的变式时，通常先排序，再区分「同一层去重」和「同一路径可否重复使用」。例如 [40 组合总和 II](https://leetcode.cn/problems/combination-sum-ii/) 中，每个输入位置只能用一次，同一层遇到相同值只开一个分支；递归下一层应从 `i+1` 开始。

## 递进练习

| 题目 | 先回答的问题 | 典型边界 |
| --- | --- | --- |
| [78 子集](https://leetcode.cn/problems/subsets/)（中等） · [详解](题解/078.md) | 为什么空集也是答案？ | 空数组得到 `[[]]`。 |
| [77 组合](https://leetcode.cn/problems/combinations/)（中等） · [详解](题解/077.md) | 还需要几个元素？如何按剩余数量剪枝？ | `n=1,k=1`。 |
| [46 全排列](https://leetcode.cn/problems/permutations/)（中等） · [详解](题解/046.md) | 为什么 `start` 不足以表示可选元素？ | 单元素数组。 |
| [39 组合总和](https://leetcode.cn/problems/combination-sum/)（中等） · [详解](题解/039.md) | 为什么下一层传 `i` 而不是 `i+1`？ | 有一个候选值恰好等于目标。 |
| [40 组合总和 II](https://leetcode.cn/problems/combination-sum-ii/)（中等） · [详解](题解/040.md) | 输入有重复值，如何避免重复组合？ | `[1,1,2]`、目标 `3`。 |
| [79 单词搜索](https://leetcode.cn/problems/word-search/)（中等） · [详解](题解/079.md) | 一个格子在当前路径不能重用，其他路径能否使用？ | 相同字母相邻的网格。 |
| [51 N 皇后](https://leetcode.cn/problems/n-queens/)（困难） · [详解](题解/051.md) | 列、两条对角线如何用集合或布尔数组表示？ | `n=1`。 |
