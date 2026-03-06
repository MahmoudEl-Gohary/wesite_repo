const API_BASE = "/api";

let authToken: string | null = localStorage.getItem("auth_token");

function setToken(token: string | null) {
  authToken = token;
  if (token) {
    localStorage.setItem("auth_token", token);
  } else {
    localStorage.removeItem("auth_token");
  }
}

function getToken(): string | null {
  return authToken;
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };

  if (authToken) {
    headers["Authorization"] = `Bearer ${authToken}`;
  }

  // Only set Content-Type for non-FormData bodies
  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

// --- Auth ---

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  role: string;
}

export async function signup(email: string, password: string, fullName: string): Promise<TokenResponse> {
  const data = await request<TokenResponse>("/auth/signup", {
    method: "POST",
    body: JSON.stringify({ email, password, full_name: fullName }),
  });
  setToken(data.access_token);
  return data;
}

export async function login(email: string, password: string): Promise<TokenResponse> {
  const data = await request<TokenResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  setToken(data.access_token);
  return data;
}

export async function getMe(): Promise<UserResponse> {
  return request<UserResponse>("/auth/me");
}

export function logout() {
  setToken(null);
}

export function isAuthenticated(): boolean {
  return !!authToken;
}

// --- Images ---

export interface ImageResponse {
  id: string;
  filename: string;
  original_name: string;
  content_type: string;
  file_size: number;
  url: string;
  uploaded_at: string;
}

export async function uploadImage(file: File): Promise<ImageResponse> {
  const formData = new FormData();
  formData.append("file", file);
  return request<ImageResponse>("/images/upload", {
    method: "POST",
    body: formData,
  });
}

export async function listImages(): Promise<ImageResponse[]> {
  return request<ImageResponse[]>("/images/");
}

export async function deleteImage(imageId: string): Promise<void> {
  return request<void>(`/images/${imageId}`, { method: "DELETE" });
}

// --- Analysis ---

export interface QAMessageResponse {
  id: string;
  role: string;
  content: string;
  created_at: string;
}

export interface AnalysisResponse {
  id: string;
  type: string;
  patient_id: string | null;
  body_part: string | null;
  findings: string | null;
  status: string;
  confidence: number | null;
  analysis_time_ms: number | null;
  created_at: string;
  image_name: string | null;
  qa_messages: QAMessageResponse[];
}

export interface AnalysisListResponse {
  items: AnalysisResponse[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export async function generateReport(
  imageId: string,
  patientId?: string,
  bodyPart?: string
): Promise<AnalysisResponse> {
  return request<AnalysisResponse>("/analysis/report", {
    method: "POST",
    body: JSON.stringify({ image_id: imageId, patient_id: patientId, body_part: bodyPart }),
  });
}

export async function askQuestion(
  imageId: string,
  question: string,
  analysisId?: string
): Promise<AnalysisResponse> {
  return request<AnalysisResponse>("/analysis/qa", {
    method: "POST",
    body: JSON.stringify({ image_id: imageId, question, analysis_id: analysisId }),
  });
}

export async function getHistory(params: {
  search?: string;
  type?: string;
  sort?: string;
  page?: number;
  per_page?: number;
}): Promise<AnalysisListResponse> {
  const query = new URLSearchParams();
  if (params.search) query.set("search", params.search);
  if (params.type) query.set("type", params.type);
  if (params.sort) query.set("sort", params.sort);
  if (params.page) query.set("page", String(params.page));
  if (params.per_page) query.set("per_page", String(params.per_page));
  return request<AnalysisListResponse>(`/analysis/history?${query.toString()}`);
}

export async function getAnalysis(analysisId: string): Promise<AnalysisResponse> {
  return request<AnalysisResponse>(`/analysis/${analysisId}`);
}
