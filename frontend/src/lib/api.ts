import axios from "axios";

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const headers: Record<string, string> = { "Cache-Control": "no-cache" };
  new Headers(init?.headers).forEach((value, key) => {
    headers[key] = value;
  });
  if (init?.body && !Object.keys(headers).some((key) => key.toLowerCase() === "content-type")) {
    headers["Content-Type"] = "application/json";
  }

  try {
    const response = await axios.request<T>({
      url: `/api/backend/${path.replace(/^\/+/, "")}`,
      method: init?.method ?? "GET",
      data: init?.body,
      headers,
      ...(init?.signal ? { signal: init.signal } : {}),
      withCredentials: true,
    });
    if (response.status === 204) return undefined as T;
    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error) && error.response) {
      const data: unknown = error.response.data;
      const detail =
        typeof data === "object" && data !== null && "detail" in data && typeof data.detail === "string"
          ? data.detail
          : undefined;
      throw new Error(detail || `Request failed (${error.response.status})`);
    }
    throw error;
  }
}

export type Application = {
  id: number;
  job: number;
  job_title: string;
  company: string;
  job_link: string;
  job_description: string;
  job_location: string;
  job_source: string;
  status: string;
  match_score: number;
  strengths: string[];
  gaps: string[];
  nigeria_applicable: boolean;
  cv_text: string;
  cover_letter: string;
  notes: string;
  fact_check_ok: boolean;
  fact_check_problems: string[];
  created_at: string;
};

export type Profile = {
  id?: number;
  name: string;
  email: string;
  phone: string;
  location: string;
  summary: string;
  experience: unknown[];
  skills: string[];
  projects: unknown[];
  education: unknown[];
  job_titles: string[];
  must_have_keywords: string[];
  avoid_words: string[];
  work_type: string;
  allowed_locations: string[];
  job_types: string[];
  seniority: string[];
  minimum_salary: number;
  posted_within_days: number;
  companies_to_avoid: string[];
  enabled_sites: string[];
  minimum_score: number;
  daily_target: number;
};

export const emptyProfile: Profile = {
  name: "",
  email: "",
  phone: "",
  location: "",
  summary: "",
  experience: [],
  skills: [],
  projects: [],
  education: [],
  job_titles: [],
  must_have_keywords: [],
  avoid_words: [],
  work_type: "remote",
  allowed_locations: [],
  job_types: [],
  seniority: [],
  companies_to_avoid: [],
  enabled_sites: [],
  minimum_salary: 0,
  posted_within_days: 14,
  minimum_score: 70,
  daily_target: 20,
};
