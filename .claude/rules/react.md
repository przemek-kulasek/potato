---
paths:
  - "**/*.{jsx,tsx}"
---

# React

Adds to `clean-code.md` and the JavaScript or TypeScript file. Where they conflict, this file wins: the class rules in `clean-code.md` apply to components and hooks.

Tools: `eslint-plugin-react-hooks` enforces the rules of hooks, and Strict Mode surfaces impure renders; keep both on.

## Purity

- Components and hooks are pure: the same props, state and context give the same output.
- Never run side effects during render; put them in event handlers, or in `useEffect` when they sync with something outside React.
- Never mutate props, state, hook arguments or hook return values; create new objects instead.
- Never change a value after passing it to JSX.

## Hooks and components

- Call hooks only at the top level of a component or custom hook: not in loops, conditions, nested functions or after an early return.
- Call hooks only from components or custom hooks, and name custom hooks `useX`.
- Render components with JSX (`<Item />`); never call a component function directly.
- Never pass a hook around as a value.

## Structure

- Give each component one job: split a component that both fetches or holds data and lays out unrelated parts of the UI.
- Keep state minimal: don't store anything you can compute from props or other state during render.
- Put shared state in the closest common parent and pass it down as props, with callbacks to change it.
- Give list items a stable `key` from the data, not the array index.

## Sources

- React, [Rules of React](https://react.dev/reference/rules)
- React, [Thinking in React](https://react.dev/learn/thinking-in-react)
- React, [Rendering lists](https://react.dev/learn/rendering-lists) (keys)
