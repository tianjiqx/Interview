# 图：遍历、拓扑排序与并查集

把问题先翻译成「节点是什么、边是什么、边有无方向」。网格中的上下左右相邻关系也是图；课程先修关系是有向边。随后判断目标是**连通块、最短步数、依赖顺序，还是动态合并集合**。

| 目标 | 常用方法 | 状态/不变量 |
| --- | --- | --- |
| 找连通块或遍历所有可达点 | DFS/BFS | 节点第一次入栈/入队时标记，避免重复。 |
| 无权图最少步数 | BFS | 队列按距离分层，第一次到达即为最短距离。 |
| 有向依赖能否完成 | 拓扑排序或三色 DFS | 入度为 0 的节点没有未完成前驱。 |
| 多次连接、查询是否同组 | 并查集 | `find(x)` 是集合代表；`union` 合并代表。 |

## 例题：200 岛屿数量

**难度：中等**

[题面](https://leetcode.cn/problems/number-of-islands/)。一个 `'1'` 格子和上下左右的 `'1'` 格子连边。逐格扫描；发现未访问陆地时，答案加一，并用 DFS/BFS 标记其整个连通块。**入队时**立即标记，才不会让两个邻居重复入队同一格。

```java
import java.util.ArrayDeque;
import java.util.Queue;

class Solution {
    public int numIslands(char[][] grid) {
        int rows = grid.length;
        int cols = grid[0].length;
        int islands = 0;
        int[][] directions = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] != '1') continue;
                islands++;
                Queue<int[]> queue = new ArrayDeque<>();
                grid[r][c] = '0'; // 题目允许修改输入时可原地标记
                queue.offer(new int[]{r, c});
                while (!queue.isEmpty()) {
                    int[] cell = queue.poll();
                    for (int[] d : directions) {
                        int nr = cell[0] + d[0], nc = cell[1] + d[1];
                        if (nr < 0 || nr >= rows || nc < 0 || nc >= cols
                                || grid[nr][nc] != '1') continue;
                        grid[nr][nc] = '0';
                        queue.offer(new int[]{nr, nc});
                    }
                }
            }
        }
        return islands;
    }
}
```

时间 `O(rows × cols)`；队列最坏 `O(rows × cols)`。如果必须保留输入，就另建 `visited`，不能直接改 `grid`。

## 例题：207 课程表

**难度：中等**

[题面](https://leetcode.cn/problems/course-schedule/)。`prerequisites[i] = [course, prerequisite]` 表示 `prerequisite → course`。统计每个课程的入度，将入度为 0 的课程入队；每完成一门课程，就删除它指出的边。最后处理节点数等于课程总数，当且仅当图无有向环。

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;

class Solution {
    public boolean canFinish(int numCourses, int[][] prerequisites) {
        List<List<Integer>> next = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) next.add(new ArrayList<>());
        int[] indegree = new int[numCourses];
        for (int[] pair : prerequisites) {
            next.get(pair[1]).add(pair[0]);
            indegree[pair[0]]++;
        }
        Queue<Integer> ready = new ArrayDeque<>();
        for (int i = 0; i < numCourses; i++) {
            if (indegree[i] == 0) ready.offer(i);
        }
        int completed = 0;
        while (!ready.isEmpty()) {
            int course = ready.poll();
            completed++;
            for (int dependent : next.get(course)) {
                if (--indegree[dependent] == 0) ready.offer(dependent);
            }
        }
        return completed == numCourses;
    }
}
```

时间与空间都是 `O(V+E)`。只有 `0 → 1 → 0` 这种有向环会阻止拓扑排序；有向图的环检测不能只用「访问过」这一种状态，应区分当前递归路径与已完成节点。

## 并查集的使用边界

并查集适合无向连通关系。例如 [547 省份数量](https://leetcode.cn/problems/number-of-provinces/) 可先把每个城市作为单独集合，再合并相连城市；最后数集合代表。[684 冗余连接](https://leetcode.cn/problems/redundant-connection/) 中，如果一条无向边的两端在加入前已经同组，这条边就形成环。路径压缩和按大小/秩合并可使单次操作的均摊代价接近常数。并查集本身不给出无权最短路，也不能直接替代课程表的有向拓扑排序。

## 递进练习

| 题目 | 方法与迁移点 | 验证问题 |
| --- | --- | --- |
| [200 岛屿数量](https://leetcode.cn/problems/number-of-islands/)（中等） · [详解](题解/200.md) | 网格连通块，DFS/BFS。 | 对角相邻算同一岛吗？ |
| [695 岛屿的最大面积](https://leetcode.cn/problems/max-area-of-island/)（中等） · [详解](题解/695.md) | 同样遍历连通块，同时累加面积。 | 全水网格返回多少？ |
| [994 腐烂的橘子](https://leetcode.cn/problems/rotting-oranges/)（中等） · [详解](题解/994.md) | 所有腐烂橘子同时作为 BFS 起点。 | 若最后还有新鲜橘子，返回什么？ |
| [207 课程表](https://leetcode.cn/problems/course-schedule/)（中等） · [详解](题解/207.md) | 入度拓扑排序，判断有向环。 | 自依赖可完成吗？ |
| [210 课程表 II](https://leetcode.cn/problems/course-schedule-ii/)（中等） · [详解](题解/210.md) | 从「是否可行」迁移到输出拓扑序。 | 多种合法顺序是否都接受？ |
| [547 省份数量](https://leetcode.cn/problems/number-of-provinces/)（中等） · [详解](题解/547.md) | 并查集或遍历，统计连通块。 | 矩阵对角线上的 1 需要特殊处理吗？ |
| [684 冗余连接](https://leetcode.cn/problems/redundant-connection/)（中等） · [详解](题解/684.md) | 加边前查询连通性。 | 为什么已连通再加边会成环？ |
