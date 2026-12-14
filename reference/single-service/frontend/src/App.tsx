import { GreetingForm } from "./features/greetings";

/** Page layout. Composes features; holds no logic of its own. */
export function App() {
  return (
    <main className="page">
      <h1>Greetings</h1>
      <GreetingForm />
    </main>
  );
}
