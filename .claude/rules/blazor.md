---
paths:
  - "**/*.razor"
  - "**/*.razor.cs"
  - "**/*.razor.css"
---

# Blazor

Adds to `clean-code.md` and `csharp.md`. Where they conflict, this file wins.

## Components

- Keep markup in `.razor` and move non-trivial C# from `@code` into a `.razor.cs` partial class.
- Declare `[Parameter]` properties as auto-properties with no logic in `get` or `set`.
- Never write to a component's own parameter after its first render; copy it to a private field and change that.
- Transform incoming parameters in `OnParametersSet{Async}`, not in the setter.
- Mark required parameters with `[EditorRequired]`, not `required` or `init`.
- Share code across components with a base class (`@inherits`) or a service, not copy and paste.

## Lifecycle

- Implement `IDisposable` or `IAsyncDisposable` and unsubscribe from every .NET event and dispose every timer the component creates.
- Dispose `DotNetObjectReference` and `IJSObjectReference` objects you create.
- Never call `StateHasChanged` in `Dispose`.
- Wrap `StateHasChanged` in `InvokeAsync` when called from outside Blazor's sync context (timers, other threads).

## Rendering

- Add `@key` to elements and components rendered in a loop from a changing list.
- Use `Virtualize` for long lists instead of rendering every row.
- In lists of hundreds or thousands of rows, render the row inline or with a `RenderFragment` instead of a child component; this wins over the small-units rule in `clean-code.md`.
- Set `IsFixed="true"` on a `CascadingValue` that doesn't change.

## Sources

- Microsoft, [ASP.NET Core Razor components](https://learn.microsoft.com/en-us/aspnet/core/blazor/components/)
- Microsoft, [Razor component disposal](https://learn.microsoft.com/en-us/aspnet/core/blazor/components/component-disposal)
- Microsoft, [Blazor rendering performance best practices](https://learn.microsoft.com/en-us/aspnet/core/blazor/performance/rendering)
