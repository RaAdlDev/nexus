import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import * as api from "../services/diagnostic-service";
import type { Answer } from "../types/question";

const key = (id: string) => ["diagnostics", id];

export const useStartDiagnostic = () => useMutation({ mutationFn: api.startDiagnostic });

export const useDiagnostic = (id: string) => useQuery({ queryKey: key(id), queryFn: () => api.getDiagnostic(id) });

export function useSubmitDiagnosticAnswer(id: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (v: { questionId: string; answer: Answer }) => api.submitDiagnosticAnswer(id, v.questionId, v.answer),
    onSuccess: (state) => queryClient.setQueryData(key(id), state),
    // For example, the question has moved on in another tab. Reload where we really are.
    onError: () => void queryClient.invalidateQueries({ queryKey: key(id) }),
  });
}

export function useCompleteDiagnostic(id: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => api.completeDiagnostic(id),
    onSuccess: (result) => {
      queryClient.setQueryData([...key(id), "result"], result);
      void queryClient.invalidateQueries({ queryKey: key(id), exact: true });
    },
  });
}

export const useDiagnosticResult = (id: string) =>
  useQuery({ queryKey: [...key(id), "result"], queryFn: () => api.getDiagnosticResult(id) });
