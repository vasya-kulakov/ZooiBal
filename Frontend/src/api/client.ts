import axios from "axios";
import type { OpenApiDocument } from "./types";

const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim() ?? "";

export const apiBaseUrl = configuredBaseUrl.replace(/\/+$/, "");

export const apiClient = axios.create({
  baseURL: apiBaseUrl,
  timeout: 20_000,
  headers: { Accept: "application/json" },
});

export async function loadOpenApiDocument(): Promise<OpenApiDocument> {
  const response = await apiClient.get<OpenApiDocument>("/openapi.json");
  if (!response.data || typeof response.data.paths !== "object") {
    throw new Error("Backend вернул некорректную OpenAPI-спецификацию.");
  }
  return response.data;
}

export function getApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data: unknown = error.response?.data;
    const status = error.response?.status;
    const details = backendDetail(data);
    if (details) {
      return status ? `${status}: ${details}` : details;
    }
    if (status) {
      return `Запрос завершился с HTTP ${status}. Проверьте данные и ограничения операции.`;
    }
    if (error.code === "ECONNABORTED") {
      return "Backend не ответил вовремя. Повторите запрос позже.";
    }
    return "Не удалось связаться с Backend. Проверьте, что сервер запущен и доступен.";
  }
  return error instanceof Error ? error.message : "Произошла неизвестная ошибка.";
}

function backendDetail(data: unknown): string | undefined {
  if (!isRecord(data)) return undefined;
  const message = data.message;
  const detail = data.detail;
  if (typeof message === "string" && message.trim()) return message;
  if (typeof detail === "string" && detail.trim()) return detail;
  if (Array.isArray(detail)) {
    const messages = detail.map((item) => {
      if (!isRecord(item)) return "";
      const location = Array.isArray(item.loc) ? item.loc.join(" → ") : "";
      const text = typeof item.msg === "string" ? item.msg : "Некорректное значение";
      return location ? `${location}: ${text}` : text;
    }).filter(Boolean);
    if (messages.length) return messages.join("\n");
  }
  if (typeof data.error === "string") return data.error;
  return undefined;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
