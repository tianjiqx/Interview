#!/usr/bin/env python3
"""Extract the documented Java solutions, compile them, and run their example/edge cases.

Requires Python 3 and a JDK (javac/java on PATH). All generated Java files live in a
TemporaryDirectory; source documents and the user's workspace are not modified.
"""
from pathlib import Path
import argparse
import json
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = r'''
class ListNode {
    int val; ListNode next;
    ListNode(int val) { this.val = val; }
    ListNode(int val, ListNode next) { this.val = val; this.next = next; }
}
class TreeNode {
    int val; TreeNode left, right;
    TreeNode(int val) { this.val = val; }
}
class Node {
    int val; Node next, random;
    Node(int val) { this.val = val; }
}
// Deterministically enumerate all 49 equally likely pairs for the Rand7 adapter.
class SolBase {
    private static int draw;
    public int rand7() {
        int pair = draw / 2;
        int value = draw % 2 == 0 ? (pair / 7) % 7 : pair % 7;
        draw++;
        return value + 1;
    }
}
'''
HELPERS = r'''
    static int assertions;
    static void check(boolean condition) {
        assertions++;
        if (!condition) throw new AssertionError("condition failed");
    }
    static void eq(Object actual, Object expected) {
        assertions++;
        if (!java.util.Objects.deepEquals(actual, expected)) {
            throw new AssertionError("actual=" + show(actual) + ", expected=" + show(expected));
        }
    }
    static String show(Object x) {
        if (x instanceof int[]) return Arrays.toString((int[]) x);
        if (x instanceof Object[]) return Arrays.deepToString((Object[]) x);
        return String.valueOf(x);
    }
    static ListNode list(int... values) {
        ListNode dummy = new ListNode(0), tail = dummy;
        for (int x : values) { tail.next = new ListNode(x); tail = tail.next; }
        return dummy.next;
    }
    static int[] values(ListNode head) {
        List<Integer> out = new ArrayList<>();
        Set<ListNode> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        while (head != null) {
            if (!seen.add(head)) throw new AssertionError("unexpected linked-list cycle");
            out.add(head.val); head = head.next;
        }
        return out.stream().mapToInt(Integer::intValue).toArray();
    }
    static TreeNode tree(Integer... data) {
        if (data.length == 0 || data[0] == null) return null;
        TreeNode root = new TreeNode(data[0]);
        Queue<TreeNode> q = new ArrayDeque<>(); q.offer(root); int i = 1;
        while (!q.isEmpty() && i < data.length) {
            TreeNode n = q.poll();
            if (data[i] != null) { n.left = new TreeNode(data[i]); q.offer(n.left); }
            i++;
            if (i < data.length && data[i] != null) { n.right = new TreeNode(data[i]); q.offer(n.right); }
            i++;
        }
        return root;
    }
    static int[] preorder(TreeNode root) {
        List<Integer> out = new ArrayList<>(); pre(root, out);
        return out.stream().mapToInt(Integer::intValue).toArray();
    }
    static void pre(TreeNode n, List<Integer> out) {
        if (n == null) return;
        out.add(n.val); pre(n.left, out); pre(n.right, out);
    }
    static int[] inorder(TreeNode root) {
        List<Integer> out = new ArrayList<>(); in(root, out);
        return out.stream().mapToInt(Integer::intValue).toArray();
    }
    static void in(TreeNode n, List<Integer> out) {
        if (n == null) return;
        in(n.left, out); out.add(n.val); in(n.right, out);
    }
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ids", nargs="*", type=int, help="Only check these problem IDs")
    args = parser.parse_args()
    cases = json.loads((ROOT / "tools/solution_cases.json").read_text())
    ids = sorted(map(int, cases)) if args.ids is None else sorted(set(args.ids))
    if not ids:
        parser.error("No problem IDs selected")
    with tempfile.TemporaryDirectory(prefix="interview-solutions-") as tmp:
        work = Path(tmp)
        sources = []
        for n in ids:
            doc = ROOT / "题解" / f"{n:03}.md"
            blocks = re.findall(r"```java\n(.*?)\n```", doc.read_text(), re.S)
            if len(blocks) != 1:
                raise SystemExit(f"{doc}: expected exactly one Java block, got {len(blocks)}")
            directory = work / f"q{n:03}"
            directory.mkdir()
            source = directory / "Test.java"
            source.write_text(
                f"package q{n:03};\n" + blocks[0] + "\n" + FIXTURES
                + "\nclass Test {\n" + HELPERS
                + "public static void main(String[] args) {\n" + cases[str(n)] + "\n}\n}\n"
            )
            sources.append(str(source))
        # One JVM runs the independent package-scoped tests without startup cost per case.
        runner = work / "Runner.java"
        names = ",".join(f'"q{n:03}.Test"' for n in ids)
        runner.write_text('''
public class Runner {
    public static void main(String[] args) throws Exception {
        String[] names = {''' + names + '''};
        int passed = 0, failed = 0, assertions = 0;
        for (String name : names) {
            Class<?> type = Class.forName(name);
            try {
                java.lang.reflect.Method main = type.getDeclaredMethod("main", String[].class);
                main.setAccessible(true); main.invoke(null, (Object) new String[0]);
                java.lang.reflect.Field field = type.getDeclaredField("assertions");
                field.setAccessible(true); assertions += field.getInt(null); passed++;
            } catch (java.lang.reflect.InvocationTargetException error) {
                failed++; System.err.println(name + ": " + error.getCause());
            }
        }
        System.out.println("solutions=" + names.length + ", passed=" + passed
            + ", failed=" + failed + ", assertions=" + assertions);
        if (failed != 0) System.exit(1);
    }
}
''')
        classes = work / "classes"
        compile_result = subprocess.run(
            ["javac", "-encoding", "UTF-8", "-d", str(classes), *sources, str(runner)],
            capture_output=True, text=True, timeout=120,
        )
        if compile_result.returncode:
            raise SystemExit(compile_result.stderr)
        subprocess.run(["java", "-cp", str(classes), "Runner"], check=True, timeout=120)


if __name__ == "__main__":
    main()
