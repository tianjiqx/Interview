# 双指针算法：核心思想、技巧与题型总结

双指针（Two Pointers）是 LeetCode 高频算法技巧之一。它不是一种固定算法，而是利用两个指针之间的位置、速度或状态关系，减少不必要的遍历，从而降低时间或空间复杂度。

通常可以将双指针分成 5 种主要类型。

## 一、双指针的五大类型

| 类型     | 指针移动方式      | 核心目的     | 典型题目           |
| ------ | ----------- | -------- | -------------- |
| 左右指针   | 从两端向中间移动    | 缩小搜索范围   | 两数之和、盛最多水的容器   |
| 快慢指针   | 同方向、不同速度    | 原地处理、检测环 | 删除重复项、寻找重复数    |
| 滑动窗口   | 左右边界同向移动    | 维护连续区间   | 最长无重复子串、最小覆盖子串 |
| 同向双指针  | 两指针同向且按条件推进 | 合并、分组、匹配 | 合并有序数组、移动零     |
| 分离链表指针 | 不同位置或不同步长   | 寻找特殊节点   | 倒数第 K 个节点、相交链表 |

其中，滑动窗口也可以视为同向双指针的一种特殊形式，快慢指针与同向指针之间也存在重叠。

## 二、左右指针（对撞指针）

核心： 两个指针从数组两端出发，根据条件决定移动哪一个指针。

示例：有序数组中寻找两数之和

### LeetCode 167「两数之和 II」

给你一个下标从 1 开始的整数数组 numbers ，该数组已按 非递减顺序排列。

请你从数组中找出满足相加之和等于目标数 target 的 两个 数。令这两个数分别是 numbers[index1] 和 numbers[index2] ，其中 1 <= index1 < index2 <= numbers.length 。

以长度为 2 的整数数组 [index1, index2] 的形式返回这两个整数的下标 index1 和 index2。

你可以假设每个输入 只对应唯一的答案 ，而且你 不可以 重复使用相同的元素。

你所设计的解决方案必须只使用常数级的额外空间。

```
public int[] twoSum(int[] numbers, int target) {
    // l + r = sum, 判断 sum 与 starget，迭代，两边向中间走
    int l = 0, r = numbers.length - 1;

    while (l < r) {
        int sum = numbers[l] + numbers[r];

        if (sum == target) {
            return new int[]{l + 1, r + 1};
        } else if (sum < target) {
            // 增大 sum
            l++;
        } else {
            // 减小 sum
            r--;
        }
    }

    return new int[]{-1, -1};
}
```

关键技巧：

- `sum < target`：左指针右移，使和变大。
- `sum > target`：右指针左移，使和变小。
- 每次移动都要能够证明：被排除的候选不可能成为答案。

适用题型：有序数组搜索、回文判断、三数之和、容器面积等。

### LeetCode 11. 盛最多水的容器

给定一个长度为 n 的整数数组 height 。有 n 条垂线，第 i 条线的两个端点是 (i, 0) 和 (i, height[i]) 。

找出其中的两条线，使得它们与 x 轴共同构成的容器可以容纳最多的水。

返回容器可以储存的最大水量。

说明：你不能倾斜容器。

```                                                             
/*
定义：
- left = 0：左边界。
- right = height.length - 1：右边界。
- maxArea：记录最大面积。

// 双指针（左右夹逼）+ 贪心算法
// 为什么必须移动较短的柱子? 证明不会错过最大面积的解

时间复杂度 O(n)
*/

class Solution {
    public int maxArea(int[] height) {
        int left = 0;
        int right = height.length - 1;
        int maxArea = 0;

        while (left < right) {
            // 1. 计算当前容器面积
            int width = right - left;
            int h = Math.min(height[left], height[right]);
            int area = width * h;

            // 2. 更新最大面积
            maxArea = Math.max(maxArea, area);

            // 3. 移动较短的一边
            if (height[left] < height[right]) {
                left++;
            } else {
                right--;
            }
        }

        return maxArea;
    }
}

```

### leetcode 15. 三数之和 (hard)
给你一个整数数组 nums ，判断是否存在三元组 [nums[i], nums[j], nums[k]] 满足 i != j、i != k 且 j != k ，同时还满足 nums[i] + nums[j] + nums[k] == 0 。请你返回所有和为 0 且不重复的三元组。

注意：答案中不可以包含重复的三元组。

示例 1：

输入：nums = [-1,0,1,2,-1,-4]
输出：[[-1,-1,2],[-1,0,1]]
解释：
nums[0] + nums[1] + nums[2] = (-1) + 0 + 1 = 0 。
nums[1] + nums[2] + nums[4] = 0 + 1 + (-1) = 0 。
nums[0] + nums[3] + nums[4] = (-1) + 2 + (-1) = 0 。
不同的三元组是 [-1,0,1] 和 [-1,-1,2] 。
注意，输出的顺序和三元组的顺序并不重要。
示例 2：

输入：nums = [0,1,1]
输出：[]
解释：唯一可能的三元组和不为 0 。
示例 3：

输入：nums = [0,0,0]
输出：[[0,0,0]]
解释：唯一可能的三元组和为 0 。

#### 解题思路

一句话概括：**排序 + 固定一个数 + 对撞双指针**。

三数之和可以看成「两数之和 II（LC 167）」外面再套一层循环：

1. **排序**：只有有序数组才能用左右指针「对着走」，也才能靠「相邻元素相等」来去重。
2. **固定第一个数** `nums[i]`，外层循环 `i` 从 `0` 到 `n-3`。
3. 问题退化为：在区间 `[i+1, n-1]` 中找两个数，使它们的和等于 `-nums[i]` —— 这就是 167 题，用 `left`、`right` 向中间夹逼。
4. **三处去重**，保证结果中不出现重复三元组。

> 题目说「答案顺序不重要」，排序后天然归一：因为始终满足 `i < left < right`，每个三元组只会被枚举一次，`[-1,0,1]` 和 `[0,-1,1]` 不可能重复产出。

#### 一、为什么对撞双指针不会漏解（正确性证明）

固定 `i` 之后，在有序区间 `[i+1, n-1]` 上令 `left = i+1`、`right = n-1`，考察 `nums[i] + nums[left] + nums[right]`：

| 情况 | 结论 | 动作 |
| --- | --- | --- |
| `sum < 0` | 数组升序，对当前 `left`，把 `right` 换成任何更小的下标和只会更小 → `left` 位置配任何 `right` 都无解 | `left++` |
| `sum > 0` | 对称地，对当前 `right`，把 `left` 换成任何更大的下标和只会更大 → `right` 位置无解 | `right--` |
| `sum == 0` | 找到一个合法三元组；固定 `i` 时可能还有其它组合 | 收答案后 `left++`、`right--` 继续 |

每一步被排除的都是「已经证明不可能成为答案」的候选，候选区间持续收缩，因此在 `left` 与 `right` 相遇之前答案不会漏。

#### 二、去重：三处都要做，少一处就出重复

| 位置 | 写法 | 为什么 |
| --- | --- | --- |
| 固定数 `i` | `if (i > 0 && nums[i] == nums[i - 1]) continue;` | 相同的 `i` 值只需当一次「组长」，后面同值的 `i` 枚举出的三元组已被第一次完全覆盖 |
| 第二个数 `left` | `while (left < right && nums[left] == nums[left - 1]) left++;` | 同一 `i` 下，重复的 `left` 值必然产出重复三元组 |
| 第三个数 `right` | `while (left < right && nums[right] == nums[right + 1]) right--;` | 与上一行对称 |

两个必须注意的细节：

- 内层去重的 `while` 一定要带 `left < right` 条件，否则会越界。
- `i` 的去重一定要写 `i > 0`，否则 `i = 0` 时会访问 `nums[-1]`。

#### 三、剪枝（可选，但面试加分）

数组升序后可以提前终止或跳过整个分支：

- `nums[i] > 0` → `break`：最小的数都大于 0，三数之和必为正。
- `nums[i] + nums[i+1] + nums[i+2] > 0` → `break`：以 `i` 开头能取到的**最小**三数和已经大于 0，后面的 `i` 只会更大。
- `nums[i] + nums[n-1] + nums[n-2] < 0` → `continue`：以 `i` 开头能取到的**最大**三数和都小于 0，这个 `i` 无解。

#### 四、样例完整走一遍

```text
排序后:  [-4, -1, -1, 0, 1, 2]
索引:      0   1   2  3  4  5

i = 0, nums[0] = -4, 目标是在 [1, 5] 找和为 4 的两数, left = 1, right = 5
  (-4, -1,  2)  sum = -3 < 0  -> left = 2
  (-4, -1,  2)  sum = -3 < 0  -> left = 3
  (-4,  0,  2)  sum = -2 < 0  -> left = 4
  (-4,  1,  2)  sum = -1 < 0  -> left = 5，与 right 相遇，结束，无解

i = 1, nums[1] = -1, 目标是在 [2, 5] 找和为 1 的两数, left = 2, right = 5
  (-1, -1,  2)  sum = 0  ✔ 收录 [-1, -1, 2]，随后 left = 3, right = 4
  (-1,  0,  1)  sum = 0  ✔ 收录 [-1,  0, 1]，随后 left = 4, right = 3，结束

i = 2, nums[2] = -1 与 nums[1] 相同  -> 被「i 去重」跳过

i = 3, nums[3] = 0, 目标是在 [4, 5] 找和为 0 的两数, left = 4, right = 5
  ( 0,  1,  2)  sum = 3 > 0  -> right = 4，与 left 相遇，结束，无解

最终结果: [[-1, -1, 2], [-1, 0, 1]]
```

#### 五、代码

```java
import java.util.*;

class Solution {
    public List<List<Integer>> threeSum(int[] nums) {
        List<List<Integer>> res = new ArrayList<>();
        if (nums == null || nums.length < 3) {
            return res;
        }

        // 1. 排序：对撞双指针 + 去重的前提
        Arrays.sort(nums);
        int n = nums.length;

        for (int i = 0; i < n - 2; i++) {

            // 2. 剪枝：最小的数都大于 0，三数之和不可能为 0
            if (nums[i] > 0) {
                break;
            }

            // 3. 固定数去重：相同的值只当一次「组长」
            if (i > 0 && nums[i] == nums[i - 1]) {
                continue;
            }

            // 4. 问题退化为 167：在 [i+1, n-1] 中找和为 -nums[i] 的两数
            int target = -nums[i];
            int left = i + 1, right = n - 1;

            while (left < right) {
                int sum = nums[left] + nums[right];

                if (sum < target) {
                    left++;          // 和太小，左指针右移可增大和
                } else if (sum > target) {
                    right--;         // 和太大，右指针左移可减小和
                } else {
                    res.add(Arrays.asList(nums[i], nums[left], nums[right]));

                    // 5. 找到答案后先同时收缩一格
                    left++;
                    right--;

                    // 6. 再跳过重复的第二个数、第三个数
                    while (left < right && nums[left] == nums[left - 1]) {
                        left++;
                    }
                    while (left < right && nums[right] == nums[right + 1]) {
                        right--;
                    }
                }
            }
        }

        return res;
    }
}
```

把内层抽成 `twoSum` 辅助方法后，和 167 题的对应关系会非常直观：

```java
private void twoSum(int[] nums, int i, List<List<Integer>> res) {
    int target = -nums[i];
    int left = i + 1, right = nums.length - 1;

    while (left < right) {
        int sum = nums[left] + nums[right];
        if (sum < target) {
            left++;
        } else if (sum > target) {
            right--;
        } else {
            res.add(Arrays.asList(nums[i], nums[left], nums[right]));
            left++;
            right--;
            while (left < right && nums[left] == nums[left - 1]) left++;
            while (left < right && nums[right] == nums[right + 1]) right--;
        }
    }
}
```

#### 六、复杂度

| 项 | 分析 |
| --- | --- |
| 时间 | 排序 `O(n log n)`；外层 `O(n)`，内层双指针在 `i` 固定时最多走 `O(n)` 步 → 总计 `O(n²)` |
| 空间 | 不计返回结果为 `O(1)`（`Arrays.sort` 对基本类型是双轴快排，递归栈 `O(log n)`） |

`O(n²)` 就是从 167 的 `O(n)` 又套了一层枚举的必然结果，也是所有 k-sum 问题的通用代价。

#### 七、常见错误

1. **忘记排序**：不对撞的前提，`left`/`right` 的移动不再有单调性，正确性直接失效。
2. **只去重 `i`，漏了 `left` / `right`**：会出现重复三元组。例如 `nums = [-2,0,0,2,2]`，固定 `i = 0`（`-2`）后，`left` 会分别在两个 `0` 上各命中一次，产出两组 `[-2,0,2]`；只做 `i` 去重挡不住它，必须靠内层的两个 `while`。
3. **内层去重 `while` 漏了 `left < right`**：下标越界（`ArrayIndexOutOfBoundsException`）。
4. **命中答案后忘记 `left++` / `right--`**：`sum` 不变，死循环。
5. **用 `Set<List<Integer>>` 去重偷懒**：能过但多花 `O(n²)` 空间，且面试官会追问能否原地去重。
6. **`i` 的上界写成 `i < n`**：`n-1`、`n-2` 位置凑不满三个数，安全写法是 `i < n - 2`。

#### 八、同族扩展

| 题目 | 与三数之和的关系 |
| --- | --- |
| LeetCode 1. 两数之和 | 无序数组，用哈希表 `O(n)`；三数之和的「排序 + 双指针」是它的有序版本对照 |
| LeetCode 167. 两数之和 II | 三数之和的内层子问题，`O(n)` 对撞 |
| LeetCode 16. 最接近的三数之和 | 同样固定 `i` + 双指针，命中时不能提前返回，要用 `Math.abs` 维护最接近值 |
| LeetCode 259. 较小的三数之和 | 当 `sum < target` 时，`left` 与 `[left+1, right]` 内任意元素都能构成合法组合，直接累加 `right - left` 再 `left++` |
| LeetCode 18. 四数之和 | 外层再套一层循环，`O(n³)`；或先两两求和再退化到两数之和；注意四数相加可能溢出，用 `long` |
| LeetCode 923. 三数之和的多种可能 | 改为计数：先去重统计频次，再按组合数相乘累加 |

通用模板可以记成一句：**k-sum = 排序 + 固定 k−2 个数 + 对撞双指针求两数之和**。

## 三、快慢指针

### LeetCode 287「寻找重复数」


给定一个包含 n + 1 个整数的数组 nums ，其数字都在 [1, n] 范围内（包括 1 和 n），可知至少存在一个重复的整数。

假设 nums 只有 一个重复的整数 ，返回 这个重复的数 。

你设计的解决方案必须 不修改 数组 nums 且只用常量级 O(1) 的额外空间。
(本节使用快慢指针：把数组看成链表，通过 Floyd 判圈找到重复数。)

#### 快慢指针：Floyd 判圈

把数组看成一张「每个位置都指向下一个位置」的图：从下标 `i` 出发，下一步到 `nums[i]`。因为 `nums[i]` 都在 `[1, n]`，沿着指针一直走，最终一定会进入一个环。

重复数就是这个环的入口：沿途第一次进入某个下标时，之后又从另一个下标指回它，意味着这个数值至少在 `nums` 中出现两次。

Floyd 算法分两阶段：

1. **在环内相遇**：慢指针每次走一步，快指针每次走两步；有环时两者最终会相遇。
2. **寻找环入口**：将一个指针重置到下标 `0`，两个指针改为每次走一步；它们再次相遇的位置就是环入口，也就是重复数。快慢指针在环内首次相遇时，另一指针从起点出发，两者同速前进会在环入口相遇。
(快慢指针第一次相遇时，它们走过的距离之差恰好是环长度的整数倍。)

a，入口距离，环内 b 相遇距离，c 回到环入口，L 环长度
a = c + q * L
指针 A 从起点出发，走 a 步，恰好到达环入口。
指针 B 从相遇点出发，走 a 步，相当于走了 c 步再绕若干圈，也恰好到达环入口。

以 `nums = [1, 3, 4, 2, 2]` 为例，下标之间的指向是 `0 → 1 → 3 → 2 → 4 → 2…`，环入口是下标 `2`。第一阶段两指针在 `4` 相遇；第二阶段从 `0` 和 `4` 出发，每次各走一步，路径为 `(1, 2) → (3, 4) → (2, 2)`，最终在 `2` 相遇。

```java
public int findDuplicate(int[] nums) {
    int slow = nums[0];
    int fast = nums[nums[0]];

    // 第一阶段：快慢指针在环内相遇
    while (slow != fast) {
        slow = nums[slow];
        fast = nums[nums[fast]];
    }

    // 第二阶段：从下标 0 和相遇点同时走一步，找到环入口
    slow = 0;
    while (slow != fast) {
        slow = nums[slow];
        fast = nums[fast];
    }

    return slow;
}
```

时间复杂度 `O(n)`，额外空间 `O(1)`；算法只沿着数组值移动指针，不修改数组。

快慢指针实际上有两种不同用途。

#### 1. 快慢指针：原地读写

一个指针负责读取数据，另一个负责维护有效数据区域。

#### LeetCode 26「删除有序数组中的重复项」

给你一个 非严格递增排列 的数组 nums ，请你 原地 删除重复出现的元素，使每个元素 只出现一次 ，返回删除后数组的新长度。元素的 相对顺序 应该保持 一致 。然后返回 nums 中唯一元素的个数。

考虑 nums 的唯一元素的数量为 k。去重后，返回唯一元素的数量 k。

nums 的前 k 个元素应包含 排序后 的唯一数字。下标 k - 1 之后的剩余元素可以忽略。

```
public int removeDuplicates(int[] nums) {
    int slow = 0;

    for (int fast = 1; fast < nums.length; fast++) {
        if (nums[fast] != nums[slow]) {
            slow++;
            nums[slow] = nums[fast];
        }
    }

    return slow + 1;
}
```

这里：

- `fast`：扫描数组，寻找符合条件的元素。
- `slow`：指向已经处理完成的有效区域的最后一个元素。

技巧：维护一个清晰的区间不变量。

例如上面的 `[0, slow]` 始终是去重后的有效区域。

#### 2. 快慢指针：不同速度（Floyd 判圈算法）

环形链表中的快慢指针

```
ListNode slow = head;
ListNode fast = head;

while (fast != null && fast.next != null) {
    slow = slow.next;
    fast = fast.next.next;

    if (slow == fast) {
        // 存在环
        return true;
    }
}

return false;
```

为什么能判断环？

如果存在环，快指针每轮比慢指针多走一步，两者之间的环上距离会不断改变，最终必然相遇。

如果不存在环，快指针先到达链表末尾。

技巧：两个指针的速度差可以揭示链表中的结构特征。

典型题目包括：

- LeetCode 141：环形链表
- LeetCode 142：环形链表 II（寻找环入口）
- LeetCode 287：寻找重复数
- LeetCode 876：链表的中间结点

## 四、滑动窗口

滑动窗口的两个指针通常是 `left` 和 `right`，它们表示一个连续区间。

核心是：

右指针扩张窗口，左指针收缩窗口。

例如 LeetCode 209「长度最小的子数组」，数组元素均为正整数。

给定一个含有 n 个正整数的数组和一个正整数 target 。

找出该数组中满足其总和大于等于 target 的长度最小的 子数组 [numsl, numsl+1, ..., numsr-1, numsr] ，并返回其长度。如果不存在符合条件的子数组，返回 0 。


```
/*
维护一个窗口 [left, right]，以及窗口内元素的总和 sum。
1. 右指针 right 向右移动，将新元素加入窗口，使 sum 增大。
2. 当 sum >= target 时，说明当前窗口满足条件，可以尝试移动 left 来缩小窗口。
3. 每次窗口满足条件时，更新最小长度。
4. 重复以上过程，直到遍历完整个数组。
关键技巧：
右指针负责寻找满足条件的窗口，左指针负责压缩窗口，寻找更优解。
*/

public int minSubArrayLen(int target, int[] nums) {
    int left = 0, sum = 0;
    int ans = Integer.MAX_VALUE;

    for (int right = 0; right < nums.length; right++) {
        // 1. 扩大窗口
        sum += nums[right];

        // 2. 窗口满足条件，尝试收缩
        while (sum >= target) {
            // 更新最短长度
            ans = Math.min(ans, right - left + 1);
            // 收缩左边界
            sum -= nums[left];
            left++;
        }
    }

    return ans == Integer.MAX_VALUE ? 0 : ans;
}
```

这里的区间 `[left, right]` 就是当前窗口。

要掌握三个问题：

1. 什么时候扩大窗口？
2. 什么时候缩小窗口？
3. 什么时候更新答案？

最重要的是根据题目的约束，判断窗口是否具有单调性。例如该题要求正整数，才能保证左边界移动后窗口和不会增大。

## 五、同向双指针

两个指针沿同一个方向遍历，但职责不同。

典型题目：LeetCode 283「移动零」。
给定一个数组 nums，编写一个函数将所有 0 移动到数组的末尾，同时保持非零元素的相对顺序。

请注意 ，必须在不复制数组的情况下原地对数组进行操作。

示例 1:

输入: nums = [0,1,0,3,12]
输出: [1,3,12,0,0]
示例 2:

输入: nums = [0]
输出: [0]

```
/*
slow： 慢指针，指向已处理的非零元素区域末尾。
fast： 快指针，指向待处理的元素。
*/
public void moveZeroes(int[] nums) {
    int slow = 0;

    for (int fast = 0; fast < nums.length; fast++) {
        if (nums[fast] != 0) {
            int temp = nums[slow];
            nums[slow] = nums[fast];
            nums[fast] = temp;
            slow++;
        }
    }
}
```

此时：

- `[0, slow)`：已处理好的非零元素。
- `[slow, fast)`：已扫描、等待处理的零元素区域。
- `[fast, n)`：尚未处理的区域（在本轮处理前）。

其本质是将数组划分成具有不同含义的逻辑区域。

## 六、分离链表指针

例如 LeetCode 19「删除链表的倒数第 N 个结点」。
给你一个链表，删除链表的倒数第 n 个结点，并且返回链表的头结点。

核心技巧是让两个指针保持固定的距离。

```
// 创建一个虚拟头结点, 处理删掉头结点情况
ListNode dummy = new ListNode(0, head);
ListNode fast = dummy, slow = dummy;

// fast 先走 n + 1 步, 最后fast 走到 末尾时，slow.next 就是 待删除节点
for (int i = 0; i <= n; i++) {
    fast = fast.next;
}

// fast 和 slow 保持固定距离
while (fast != null) {
    fast = fast.next;
    slow = slow.next;
}

// slow 指向待删除节点的前一个节点
slow.next = slow.next.next;

return dummy.next;
```

这里 `fast` 与 `slow` 的相对距离始终保持不变，所以当 `fast` 到达末尾时，`slow` 就能定位到倒数第 N 个节点的前驱。

## 七、LeetCode 高频双指针题目

按学习难度推荐以下练习顺序：

| 题目                       | 类型   | 难度 | 核心技巧   |
| ------------------------ | ---- | -- | ------ |
| LeetCode 125. 验证回文串      | 左右指针 | 简单 | 对撞     |
| LeetCode 283. 移动零        | 同向指针 | 简单 | 原地交换   |
| LeetCode 26. 删除有序数组中的重复项 | 快慢指针 | 简单 | 原地去重   |
| LeetCode 167. 两数之和 II    | 左右指针 | 中等 | 利用排序   |
| LeetCode 11. 盛最多水的容器     | 左右指针 | 中等 | 贪心缩小   |
| LeetCode 15. 三数之和        | 左右指针 | 中等 | 排序、去重  |
| LeetCode 209. 长度最小的子数组   | 滑动窗口 | 中等 | 动态区间   |
| LeetCode 3. 无重复字符的最长子串   | 滑动窗口 | 中等 | 维护窗口状态 |
| LeetCode 141. 环形链表       | 快慢指针 | 简单 | 环检测    |
| LeetCode 142. 环形链表 II    | 快慢指针 | 中等 | 环入口    |
| LeetCode 287. 寻找重复数      | 快慢指针 | 中等 | 隐式链表   |
| LeetCode 42. 接雨水         | 左右指针 | 困难 | 两侧最大值  |

## 八、如何判断题目应该使用哪种双指针？

双指针题型判断路线

题目是否涉及数组、字符串或链表的两个位置？

有序数组、两端比较

左右指针

原地删除、移动、去重

读写双指针

连续子数组、子串

滑动窗口

链表环、重复数

快慢指针

倒数节点、固定间隔

距离双指针

## 九、最重要的三个编程技巧

技巧 1：先定义每个指针的含义。

例如 `fast` 指向待检查元素，`slow` 指向有效区域的下一个写入位置。不要在写循环后才考虑其含义。

技巧 2：定义循环不变量。

每次循环前后，必须保证一个稳定的性质。例如：

- 左右指针：答案仍在候选区间内。
- 原地读写：`[0, slow)` 始终保存有效结果。
- 滑动窗口：`[left, right]` 始终对应当前维护的窗口。

技巧 3：证明为什么移动指针不会错过答案。

这是双指针算法最关键的部分。不能仅凭直觉决定移动左指针还是右指针，必须从有序性、单调性、距离关系或其他题目条件来证明。

最后，双指针和二分查找有一个共同的核心：

二分查找通过排除一半候选来提高效率；双指针通过维护两个位置之间的关系，避免重复搜索。

在学习阶段，建议优先熟练掌握「左右指针、原地读写双指针、滑动窗口」三类，再深入 Floyd 判圈算法。


### leetcode 42 接雨水（Trapping Rain Water）

https://leetcode.cn/problems/trapping-rain-water/

给定一个非负整数数组，表示每个柱子的高度。请计算在这些柱子之间可以接多少水。

每个位置的“储水量”由其左右两边的最低高度决定。
常用方法包括双指针法、单调栈或动态规划。

思路：
双指针法：从两端向中间遍历，维护当前最左和最右的最大高度，每一步计算当前柱子的储水量。
单调栈法：通过维护一个递减栈来找到左右边界，从而确定每个位置可以接多少水。

双指针法：时间 O(n)，空间 O(1)
单调栈法：时间 O(n)，空间 O(n)

```java

```

/*
直方图中最大的矩形（Largest Rectangle in Histogram）

给定一个非负整数数组，表示直方图的柱子高度。找出其中能形成的最大矩形面积。

🔍 解题核心：
每个柱子可以看作是矩形的高，宽度由左右第一个比它矮的柱子确定。
常用方法为 单调栈。
🧠 思路分析：
通过维护一个递增栈来找到每个柱子右边界（即右边第一个较小的元素）。
每个高度可以扩展到尽可能远，从而形成最大面积。
📘 复杂度：
时间 O(n)，空间 O(n)
*/


/*
最大乘积问题

给定一个整数数组，找出两个元素的乘积最大值。

🔍 解题核心：
可能是正数、负数或零。需考虑极端值。
常用方法为 排序后比较首尾元素 或 一次遍历维护最大值和最小值。
🧠 思路分析：
若数组有正负，最大乘积可能出现在两个最大的正数或两个最小的负数之间。
使用两次扫描分别记录最大与次大、最小与次小的数，然后比较所有组合。
📘 复杂度：
时间 O(n)，空间 O(1)
*/
