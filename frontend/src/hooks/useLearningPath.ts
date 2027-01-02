import { useQuery } from "@tanstack/react-query";
import { getLearningPath } from "../services/learning-path-service";


export const useLearningPath = (skillId: string) =>
  useQuery({ queryKey: ["learning-paths", skillId], queryFn: () => getLearningPath(skillId), staleTime: 0 });
