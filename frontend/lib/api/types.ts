export type UserRole = "admin" | "member";

export interface User {
  id: string;
  email: string;
  full_name: string | null;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export type WorkflowStatus = "pending" | "running" | "completed" | "failed" | "cancelled";

export interface WorkflowRun {
  id: string;
  project_id: string;
  goal: string;
  status: WorkflowStatus;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export type TaskStatus = "pending" | "in_progress" | "blocked" | "completed" | "failed";

export interface Task {
  id: string;
  workflow_run_id: string;
  agent_id: string | null;
  parent_task_id: string | null;
  title: string;
  status: TaskStatus;
  input: Record<string, unknown>;
  output: { content?: string } | null;
  created_at: string;
}

export type AgentType = "planner" | "research" | "marketing" | "sales" | "finance" | "report" | "devops";

export interface Notification {
  id: string;
  type: string;
  payload: Record<string, unknown>;
  read_at: string | null;
  created_at: string;
}
