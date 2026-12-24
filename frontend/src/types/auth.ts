export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "student" | "teacher";
}
