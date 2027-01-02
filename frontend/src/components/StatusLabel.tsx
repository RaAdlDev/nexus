import type { SkillStatus } from "../types/diagnostic";

export const statusText: Record<SkillStatus, string> = {
  demonstrated: "Understanding shown",
  developing: "Still developing",
  needs_attention: "Needs attention",
  not_assessed: "Not assessed",
};

export default function StatusLabel({ status }: { status: SkillStatus }) {
  return (
    <span className="status" data-status={status}>
      {statusText[status]}
    </span>
  );
}
