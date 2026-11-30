# Trie 与位运算

这两个专题都处理「按位置组织信息」，但位置含义不同：Trie 的一层对应字符串的下一个字符，位运算的一位对应整数的二进制位。先判断题目需要**前缀共享**还是**位的代数性质**。

## Trie：共享字符串前缀

[208 实现 Trie](https://leetcode.cn/problems/implement-trie-prefix-tree/) 的节点表示从根走到当前位置的一个前缀。节点还需保存 `end`：若插入 `app` 和 `apple`，`app` 是单词；只插入 `apple` 时，`app` 仅是前缀。题目约束字符为小写英文字母，故可以使用长度 26 的数组。

```java
class Trie {
    private static class Node {
        Node[] children = new Node[26];
        boolean end;
    }

    private final Node root = new Node();

    public void insert(String word) {
        Node node = root;
        for (int i = 0; i < word.length(); i++) {
            int index = word.charAt(i) - 'a';
            if (node.children[index] == null) {
                node.children[index] = new Node();
            }
            node = node.children[index];
        }
        node.end = true;
    }

    public boolean search(String word) {
        Node node = walk(word);
        return node != null && node.end;
    }

    public boolean startsWith(String prefix) {
        return walk(prefix) != null;
    }

    private Node walk(String text) {
        Node node = root;
        for (int i = 0; i < text.length(); i++) {
            node = node.children[text.charAt(i) - 'a'];
            if (node == null) return null;
        }
        return node;
    }
}
```

长度为 `L` 的插入、查询时间均为 `O(L)`；空间与所有已创建节点数有关。数组子节点适合小而固定的字符集；字符集大或稀疏时可考虑映射。Trie 能快速查询前缀，不等于任意子串搜索。

## 位运算：先列真值，再套性质

- `x ^ x = 0`，`x ^ 0 = x`：[136 只出现一次的数字](https://leetcode.cn/problems/single-number/) 中其他数都出现两次时，所有元素异或后的结果就是独出现的数。不能直接套用到「其他数出现三次」的变式。
- `x & (x - 1)` 清除二进制中最低位的 `1`：[191 位 1 的个数](https://leetcode.cn/problems/number-of-1-bits/) 可用它循环计数，最多执行整数位数次。
- `x & -x` 提取最低位的 `1`；理解时可先用固定宽度补码和小整数手算，Java 负数的右移 `>>` 会补符号位，而 `>>>` 补 `0`。

```java
class Solution {
    public int singleNumber(int[] nums) {
        int answer = 0;
        for (int value : nums) answer ^= value;
        return answer;
    }
}
```

这段代码时间 `O(n)`、额外空间 `O(1)`。用 `[4,1,2,1,2] → 4` 验证，再口头说明异或的交换律、结合律为何让成对元素抵消。

## 递进练习

| 题目 | 关键决定 | 自检问题 |
| --- | --- | --- |
| [208 实现 Trie](https://leetcode.cn/problems/implement-trie-prefix-tree/)（中等） · [详解](题解/208.md) | `end` 区分完整单词和前缀。 | 只插入 `apple`，`search("app")` 与 `startsWith("app")` 各是什么？ |
| [211 添加与搜索单词](https://leetcode.cn/problems/design-add-and-search-words-data-structure/)（中等） · [详解](题解/211.md) | 遇到 `.` 时尝试所有非空子节点。 | 为什么普通的单一路径查询不够？ |
| [212 单词搜索 II](https://leetcode.cn/problems/word-search-ii/)（困难） · [详解](题解/212.md) | 多个单词共享前缀；网格 DFS 及时剪掉 Trie 中不存在的前缀。 | 怎样防止同一格在一条路径上被重复用？ |
| [136 只出现一次的数字](https://leetcode.cn/problems/single-number/)（简单） · [详解](题解/136.md) | 异或抵消成对元素。 | 输入只有一个元素时？ |
| [191 位 1 的个数](https://leetcode.cn/problems/number-of-1-bits/)（简单） · [详解](题解/191.md) | 清除最低位的 `1`。 | 为什么直接对负数使用 `>>` 循环可能不终止？ |
| [338 比特位计数](https://leetcode.cn/problems/counting-bits/)（简单） · [详解](题解/338.md) | `bits[i] = bits[i >> 1] + (i & 1)`。 | 基础状态 `bits[0]` 是多少？ |
| [201 数字范围按位与](https://leetcode.cn/problems/bitwise-and-of-numbers-range/)（中等） · [详解](题解/201.md) | 只有左右端点的公共高位前缀能保留。 | `[5,7]` 的结果是多少？ |
