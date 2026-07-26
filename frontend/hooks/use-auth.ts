"use client";

import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { api, ApiError } from "@/lib/api/client";
import { useAuthStore } from "@/lib/stores/auth-store";
import type { User } from "@/lib/api/types";

interface Token {
  access_token: string;
  token_type: string;
}

export function useLogin() {
  const router = useRouter();
  const setSession = useAuthStore((s) => s.setSession);

  return useMutation({
    mutationFn: async ({ email, password }: { email: string; password: string }) => {
      const token = await api.post<Token>("/auth/login", { email, password });
      // Stash the token immediately so the /auth/me call below is authenticated.
      useAuthStore.setState({ accessToken: token.access_token });
      const user = await api.get<User>("/auth/me");
      return { token, user };
    },
    onSuccess: ({ token, user }) => {
      setSession(token.access_token, user);
      router.push("/");
    },
  });
}

export function useRegister() {
  const login = useLogin();

  return useMutation({
    mutationFn: async (fields: { email: string; password: string; full_name?: string }) => {
      await api.post<User>("/auth/register", fields);
      return fields;
    },
    onSuccess: ({ email, password }) => {
      login.mutate({ email, password });
    },
  });
}

export function loginErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return "That email or password isn't right.";
    return error.message;
  }
  return "Something went wrong. Try again.";
}
