EPSILON = 'ε'
PRECEDENCE = {'|': 1, '.': 2, '*': 3, '+': 3, '?': 3}


def tokenize_regex(expr):
    tokens, i = [], 0
    while i < len(expr):
        if expr[i] == '\\':
            i += 1
            if i == len(expr):
                raise ValueError("Dangling '\\'")
            tokens.append(('char', expr[i]))
        elif expr[i] == EPSILON:
            tokens.append(('eps', EPSILON))
        elif expr[i] in '|*+?()':
            tokens.append(('op', expr[i]))
        else:
            tokens.append(('char', expr[i]))
        i += 1

    # Add '.' for implicit concatenation like ab or (a)b
    result = []
    for idx, cur in enumerate(tokens):
        result.append(cur)
        if idx + 1 < len(tokens):
            nxt = tokens[idx + 1]
            if (cur[0] != 'op' or cur[1] in ')*+?') and (nxt[0] != 'op' or nxt[1] == '('):
                result.append(('op', '.'))
    return result


def infix_to_postfix(tokens):
    postfix, op_stack = [], []
    for kind, val in tokens:
        if kind != 'op':
            postfix.append((kind, val))
        elif val == '(':
            op_stack.append(val)
        elif val == ')':
            while op_stack and op_stack[-1] != '(':
                postfix.append(('op', op_stack.pop()))
            if not op_stack:
                raise ValueError("Extra ')'")
            op_stack.pop()
        else:
            while op_stack and op_stack[-1] != '(' and PRECEDENCE[op_stack[-1]] >= PRECEDENCE[val]:
                postfix.append(('op', op_stack.pop()))
            op_stack.append(val)

    while op_stack:
        if op_stack[-1] == '(':
            raise ValueError("Missing ')'")
        postfix.append(('op', op_stack.pop()))
    return postfix


def build_thompson_nfa(postfix):
    state_num, edges, stack = 0, [], []
    new_state = lambda: (state_num := state_num + 1) - 1
    add_edge = lambda u, v, sym=EPSILON: edges.append((u, v, sym))

    for kind, val in postfix:
        if kind in ('char', 'eps'):
            s, f = new_state(), new_state()
            add_edge(s, f, val if kind == 'char' else EPSILON)
            stack.append((s, f))
        elif val == '.':
            right, left = stack.pop(), stack.pop()
            add_edge(left[1], right[0])
            stack.append((left[0], right[1]))
        elif val == '|':
            right, left = stack.pop(), stack.pop()
            s, f = new_state(), new_state()
            for x in (left[0], right[0]):
                add_edge(s, x)
            for y in (left[1], right[1]):
                add_edge(y, f)
            stack.append((s, f))
        else:  # *, +, ?
            frag = stack.pop()
            s, f = new_state(), new_state()
            add_edge(s, frag[0])
            add_edge(frag[1], f)
            if val != '?':
                add_edge(frag[1], frag[0])
            if val != '+':
                add_edge(s, f)
            stack.append((s, f))

    start, accept = stack.pop()
    return state_num, edges, start, accept


def epsilon_closure(edges, states):
    visited, stack = set(states), list(states)
    while stack:
        cur = stack.pop()
        for u, v, sym in edges:
            if u == cur and sym == EPSILON and v not in visited:
                visited.add(v)
                stack.append(v)
    return visited


def matches_text(nfa, text):
    _, edges, start, accept = nfa
    cur_states = epsilon_closure(edges, {start})
    for ch in text:
        next_states = {v for u, v, sym in edges if u in cur_states and sym == ch}
        cur_states = epsilon_closure(edges, next_states)
    return accept in cur_states


def main():
    pattern = input('Regex: ').strip()
    postfix = infix_to_postfix(tokenize_regex(pattern))
    nfa = build_thompson_nfa(postfix)
    print('Postfix:', ' '.join(v for _, v in postfix))
    while (text := input('> ')) != '':
        print('accepted' if matches_text(nfa, text) else 'rejected')


if __name__ == '__main__':
    main()
