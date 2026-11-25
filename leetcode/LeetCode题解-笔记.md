# LeetCode-笔记

[TOC]

解题办法：

抓住题目特征，匹配解题思想，根据解题思想进行建模，考虑细节，实现，用例测试，边界测试。



通用算法思想：

- 分治法
  - 大问题可以被分解为两个、多个相同，类似的子问题，最后合并子问题的解
  - 应用
    - 二分法
    - 快速，归并排序
    - 二叉树递归，迭代
    - 分布式计划两阶段聚合，MapReduce
- 动态规划
  - 原问题分解为简单的子问题（降维，添加限制），具有重叠子问题，最优子结构性质
  - 一维，二维，区间
  - 应用
    - 斐波那契数列
    - 背包问题
    - 字符串问题，最长公共子串
- 贪心算法
  - 每一步，都采取当前最好，最优的选择，问题具有局部最优，也是全局最优性质
  - 应用
    - 最短路径，最小生成树，哈夫曼编码


## 5.树



REF

- [二叉树后序遍历的两种易写的非递归写法](https://zhuanlan.zhihu.com/p/80578741)

## 数据结构



### 位运算

#### 二进制1的个数、位运算的加法

```c++
/*
原码：符号位和二进制数的绝对值
反码：正数的反码等于其原码，负数的反码是其原码除符号位外，按位取反。
补码：正数的补码等于其原码，负数的补码是其反码加1。
计算机中的二进制是用补码表示。
补码直接计算使用溢出原理，保证正确。
最小值：1000000... =-2^(N-1), 11111... = -1 
*/


/* 剑指10：二进制1的个数
实现函数，输入整数，输出该数二进制表示中1的个数
陷阱：右移位，检查最右位是否为1，负数，导致循环。
解法1：使用无符号，32为整形1，逐一试探没一位，O(n)
*/
int NumberOf1(int n) {
    int count =0;
    unsinned int flag =1;
    // 循环32次
    while(flag) {
        if (n&flag){
            count++;
        }
        flag = flag <<1;
    }
    return count;
}
/*
解法2：
技巧：把一个整数减去1，再和原整数做与运算，会把原整数最右边一个1变成0。
边界测试：正数（1,0x7FFFF），负数(0x80000,0xFFFFFF)，0
*/
int NumberOf1(int n) {
	int count = 0;
    while(n){
        count++;
        n=(n-1)&n;
    }
    return count;
}

/*
利用解法2的技巧，可以判断相似问题
- 判断一个整数是不是2的整数次方（二进制中有且只有一位是1）
- 输入两个整数m和n，计算该变m的二进制多少位，才能等到n。分成2步，第一步m异或n，第二步计算结果中1的个数。
*/

/*
剑指47：位运算的加法
原理：位相加，不考虑进位，等于异或。
进位是1+1,情况，等于与操作，然后左移1位。
最后，将进位与异或结果相加，相加过程重复前两部，知道无进位。
*/
int BitAdd(int num1, int num2){
    int sum,carry;
    while(num2!=0) {
        sum = num1^num2;
        carrry = (num1 & num2) <<1;
        
        num1=sum;
        num2=carry;
    }
    return num1;
}

// 交换2个变量的值,不使用新变量
// 基于加减      基于异或(a^a=0,a^0=a)
// a=a+b;       a=a^b;
// b=a-b;		b=a^b;(a^b^b=a)
// a=a-b;		a=a^b;(a^b^a=b)


```

### 并查集



### 跳表SkipList



### B树



### Trie (前缀树)

递归的定义

- 26个子孩子（孩子也是Trie树）
- 是否是一个单词末尾节点（精确查找，避免长单词路径覆盖，导致误存在）

基本方法

- 初始化
- 插入
- 搜索
- 前缀搜索

 

### 图

- 图的存储结构
  - 临接矩阵
  - 临接链表

- DFS
  - 辅助数组visited[]，从0 开始，到n结束，标记节点是否访问过
  - 访问过程，从顶点V0开始访问器一个未被访问过的临接顶点，然后再继续从该顶点出发访问
    - 没有未被访问过的顶点，回退到，仍有临接顶点的顶点，重复过程。
- BFS
  - 辅助数组visited[]，从0 开始，到n结束，标记节点是否访问过
  - 辅助队列，记录已经访问的节点，直到队列为空
  - 访问过程，从顶点V0开始访问并入队，出队时将所有临接的顶点入队



最小生成树

- 带权边的代价最小的生成树
- prim算法
  - 初始顶点集合，然后从其顶点出发选择代价最小的边，将其另一个节点加入集合
  - 再从顶点集合中挑选代价最小的边，加入新的顶点
  - 重复直至所有的顶点加入
- kruskal算法
  - 初始n个顶点，无边
  - 在边集合中挑选代价最小的边，并且该边可以连接2个连通分量，然后边集合中删除
  - 重复，直到所有的顶点都在一个连通分量



### 哈希表Map

映射的集合。

```java
import java.util.*;
Map<String, Integer> map = new HashMap<String, Integer>();
map.put("bill", 98);
map.put("ryan", 99);
boolean exist = map.containsKey("ryan"); // check key exists in map
int point = map.get("bill"); // get value by key
int point = map.remove("bill") // remove by key, return value
Set<String> set = map.keySet();
// iterate Map
for (Map.Entry<String, Integer> entry : map.entrySet()) {
	String key = entry.getKey();
	int value = entry.getValue();
}
```



### 栈Stack

LIFO，先进后出。

```java
import java.util.*;
// 双端队列代替stack，性能更好
Deque<Integer> stack = new ArrayDeque<Integer>();
s.size(); // size of stack
```

重要方法：

- boolean isEmpty() - 判断栈是否为空， 若使用 Stack 类构造则为 empty()  
- E peek() - 取栈顶元素， 不移除 
- E pop() - 移除栈顶元素并返回该元素 
- E push(E item) - 向栈顶添加元素

#### 有效的括号、最小栈

```java
/*
leetcode20:有效的括号
给定一个只包括 '('，')'，'{'，'}'，'['，']' 的字符串 s ，判断字符串是否有效。
有效字符串需满足：
左括号必须用相同类型的右括号闭合。
左括号必须以正确的顺序闭合。
*/
class Solution {
    public boolean isValid(String s) {
        int n = s.length();
        if (n % 2 == 1) {
            return false;
        }

        Map<Character, Character> pairs = new HashMap<Character, Character>() {{
            put(')', '(');
            put(']', '[');
            put('}', '{');
        }};
        Deque<Character> stack = new ArrayDeque<Character>();
        for (int i = 0; i < n; i++) {
            char ch = s.charAt(i);
            if (pairs.containsKey(ch)) {
                if (stack.isEmpty() || stack.peek() != pairs.get(ch)) {
                    return false;
                }
                stack.pop();
            } else {
                stack.push(ch);
            }
        }
        return stack.isEmpty();
    }
}

/*
leetcode:
设计一个支持 push ，pop ，top 操作，并能在常数时间内检索到最小元素的栈。

push(x) —— 将元素 x 推入栈中。
pop() —— 删除栈顶的元素。
top() —— 获取栈顶元素。
getMin() —— 检索栈中的最小元素。

解题方法；
1. 辅助类，定义ListNode，带有min属性，push操作头插入，并且新的头节点记录当前的min，pop，删除头节点，min值还是是当前头节点的min。top，头节点。min，头节点的min。
2. 双栈，栈1存放需要压栈的值，栈2存放最小值。push，先栈1，入栈。栈2为空，或者当前最小值大于或等于入栈值，入栈新最小值到栈2；pop，先出栈1，出栈结果等于当前最小值，那么栈2也出栈；top，栈1的栈顶，min，栈2的栈顶。

https://leetcode-cn.com/leetbook/read/top-interview-questions-easy/xnkq37/
*/

class MinStack {
    //链表头，相当于栈顶
    private ListNode head;

    //压栈，需要判断栈是否为空
    public void push(int x) {
        if (empty())
            head = new ListNode(x, x, null);
        else
            head = new ListNode(x, Math.min(x, head.min), head);
    }

    //出栈，相当于把链表头删除
    public void pop() {
        if (empty())
            throw new IllegalStateException("栈为空……");
        head = head.next;
    }

    //栈顶的值也就是链表头的值
    public int top() {
        if (empty())
            throw new IllegalStateException("栈为空……");
        return head.val;
    }

    //链表中头结点保存的是整个链表最小的值，所以返回head.min也就是
    //相当于返回栈中最小的值
    public int getMin() {
        if (empty())
            throw new IllegalStateException("栈为空……");
        return head.min;
    }

    //判断栈是否为空
    private boolean empty() {
        return head == null;
    }
}

class ListNode {
    public int val;
    public int min;//最小值
    public ListNode next;

    public ListNode(int val, int min, ListNode next) {
        this.val = val;
        this.min = min;
        this.next = next;
    }
}

class MinStack {
    //栈1存放的是需要压栈的值
    Stack<Integer> stack1 = new Stack<>();
    //栈2存放的是最小值
    Stack<Integer> stack2 = new Stack<>();

    public void push(int x) {
        stack1.push(x);
        if (stack2.empty() || x <= getMin())
            stack2.push(x);
    }

    public void pop() {
        //如果出栈的值等于最小值，说明栈中的最小值
        //已经出栈了，因为stack2中的栈顶元素存放的
        //就是最小值，所以stack2栈顶元素也要出栈
        if (stack1.pop() == getMin())
            stack2.pop();
    }

    public int top() {
        return stack1.peek();
    }

    public int getMin() {
        return stack2.peek();
    }
}
```



### 队列Queue

FIFO，先进先出。

```java
import java.util.*;
Queue<Integer> q = new LinkedList<Integer>();
int qLen = q.size(); // get queue length
```

重要方法：

- boolean add(E e) - 加入队尾
- E remove() - 移除队首，队列空抛出异常，poll返回null
- E peek() - 返回队首元素，不移除，队列空返回null，element()抛出异常



### 集合Set

不重复元素集合。

```java
import java.util.*;
Set<String> hash = new HashSet<String>();
hash.add("billryan");
hash.contains("billryan");
hash.size();
```

- HashSet：散列函数，无序，查询最快
- TreeSet：红黑树，有序

重要方法：

- boolean isEmpty() - 是否空集
- boolean add(E e) - 添加元素
- boolean remove(Object o) - 删除元素



### 字符串

```java
/**
perm 枚举所有可能
递归，分治
perm(n)= n!
*/

public static List<String> subpermm(List<String> list ) {
    int len = list.size();
    if (len ==1) return list;
    List<String> retList = new ArrayList<>();
    //System.out.println(Arrays.toString(list.toArray()));

    for (int i=0; i < len;i++) {
        String s = ""+list.get(i);
        List<String> l = new ArrayList<>();
        l.addAll(list);
        l.remove(i);
        List<String> ret =  subpermm(l);
        for (int j=0; j< ret.size(); j++ ){
            retList.add(s + ret.get(j));
        }
    }
    return retList;
}

public static void perm(int n) {
    List<String> retList = new ArrayList<>();
    for (int i =0; i < n; i++){
        retList.add(""+ (i+1));
    }

    System.out.println(Arrays.toString(retList.toArray()));
    List<String> list = subpermm(retList);

    for(int i =0; i < list.size(); i++) {
        System.out.println(list.get(i));
    }
}
```

### 双指针技巧


/*
11. 盛最多水的容器 https://leetcode.cn/problems/container-with-most-water/description/

给定一个长度为 n 的整数数组 height 。有 n 条垂线，第 i 条线的两个端点是 (i, 0) 和 (i, height[i]) 。
找出其中的两条线，使得它们与 x 轴共同构成的容器可以容纳最多的水。
返回容器可以储存的最大水量。
说明：你不能倾斜容器。

目标最大化 area=min(height[left],height[right])×(right−left)

关键思想（双指针法）
我们可以使用双指针法来高效地遍历所有可能的两个垂直线，并找到最大容量：

初始化两个指针 left = 0 和 right = len(height) - 1，分别指向数组的起点和终点。
在每一步中：
    计算当前两根垂直线所形成的容器的面积。
    更新最大值。
    如果 height[left] < height[right]，则移动左指针（因为更矮的一边限制了容量），否则移动右指针。
    这一步是关键：每次只移动较小的那一个。这样做的原因是，在当前的两个位置中，较短的那个是瓶颈，无法再容纳更多的水。如果将它往内移，则有可能找到更高的线，从而提升面积。

时间复杂度：O(n)
空间复杂度：O(1)
*/

```python
def maxArea(height):
    left = 0
    right = len(height) - 1
    max_area = 0
    
    while left < right:
        current_area = min(height[left], height[right]) * (right - left)
        if current_area > max_area:
            max_area = current_area
        
        # 每次移动较小的指针
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    
    return max_area

```

