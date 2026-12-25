import type { ReactNode } from "react";
import type { UseQueryResult } from "@tanstack/react-query";



export default function QueryState<T>({
  query,
  children,
}: {
  query: UseQueryResult<T>;
  children: (data: T) => ReactNode;
}) {
  if (query.isPending) return <p>Loading…</p>;
  if (query.isError) {
    return (
      <p role="alert">
        {query.error.message} <button onClick={() => void query.refetch()}>Try again</button>
      </p>
    );
  }
  return <>{children(query.data)}</>;
}
