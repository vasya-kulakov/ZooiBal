import { useState, type FormEvent } from "react";
import { apiClient, getApiErrorMessage } from "../api/client";
import { resolveSchema } from "../api/openapi";
import type { ApiOperation, OpenApiDocument } from "../api/types";
import { ResponseView } from "./ResponseView";
import { SchemaForm, serializeSchemaValue, validateSchemaValue, type FormValue } from "./SchemaForm";

interface OperationPanelProps {
  document: OpenApiDocument;
  operation: ApiOperation;
  sectionKey: string;
}

const methodLabels: Record<ApiOperation["method"], string> = {
  get: "Получить",
  post: "Создать",
  put: "Сохранить",
  patch: "Обновить",
  delete: "Удалить",
};

export function OperationPanel({ document, operation, sectionKey }: OperationPanelProps) {
  const [parameters, setParameters] = useState<Record<string, string>>({});
  const [body, setBody] = useState<FormValue>();
  const [result, setResult] = useState<unknown>();
  const [hasResult, setHasResult] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [success, setSuccess] = useState("");
  const requestSchema = operation.operation.requestBody?.content?.["application/json"]?.schema;
  const queryParameters = operation.parameters.filter((parameter) => parameter.in === "query");
  const pathParameters = operation.parameters.filter((parameter) => parameter.in === "path");
  const isAnalytics = sectionKey === "analytics";

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSuccess("");
    setHasResult(false);
    setBusy(true);

    try {
      if (requiresConfirmation(operation) && !window.confirm(confirmationMessage(operation))) {
        setBusy(false);
        return;
      }

      const requestPath = operation.path.replace(/\{([^}]+)\}/g, (_match, name: string) => {
        const value = parameters[`path:${name}`];
        if (!value) throw new Error(`Заполните параметр пути «${name}».`);
        return encodeURIComponent(value);
      });
      const search = new URLSearchParams();
      for (const parameter of queryParameters) {
        const value = parameters[`query:${parameter.name}`];
        if (!value) continue;
        const schema = resolveSchema(document, parameter.schema);
        if (schema.type === "array") {
          const values = value.split(",").map((item) => item.trim()).filter(Boolean);
          values.forEach((item) => search.append(parameter.name, item));
        } else {
          search.append(parameter.name, value);
        }
      }

      let requestBody: string | undefined;
      if (requestSchema) {
        validateSchemaValue(body, requestSchema, document, operation.operation.requestBody?.required);
        if (body !== undefined || operation.operation.requestBody?.required) {
          requestBody = serializeSchemaValue(body, requestSchema, document);
        }
      }

      const response = await apiClient.request({
        method: operation.method,
        url: requestPath,
        params: search,
        data: requestBody,
        headers: requestBody ? { "Content-Type": "application/json" } : undefined,
      });
      setResult(response.data);
      setHasResult(true);
      setSuccess(operation.method === "get" ? "" : "Операция успешно выполнена.");
    } catch (requestError) {
      setError(getApiErrorMessage(requestError));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="operation-panel">
      <div className="operation-heading">
        <div>
          <div className="operation-title-row">
            <span className={`method-badge method-${operation.method}`}>{operation.method.toUpperCase()}</span>
            <h2>{operation.operation.summary || methodLabels[operation.method]}</h2>
          </div>
          <code className="endpoint-path">{operation.path}</code>
          {operation.operation.description && <p className="operation-description">{operation.operation.description}</p>}
        </div>
      </div>

      <form className="operation-form" onSubmit={submit}>
        {pathParameters.length > 0 && (
          <section className="form-section">
            <h3>Параметры адреса</h3>
            <div className="parameter-grid">
              {pathParameters.map((parameter) => (
                <ParameterField key={`${parameter.in}:${parameter.name}`} parameter={parameter} document={document} value={parameters[`path:${parameter.name}`] ?? ""} onChange={(value) => setParameters({ ...parameters, [`path:${parameter.name}`]: value })} />
              ))}
            </div>
          </section>
        )}
        {queryParameters.length > 0 && (
          <section className="form-section">
            <h3>Фильтры и параметры</h3>
            <div className="parameter-grid">
              {queryParameters.map((parameter) => (
                <ParameterField key={`${parameter.in}:${parameter.name}`} parameter={parameter} document={document} value={parameters[`query:${parameter.name}`] ?? ""} onChange={(value) => setParameters({ ...parameters, [`query:${parameter.name}`]: value })} />
              ))}
            </div>
          </section>
        )}
        {requestSchema && (
          <section className="form-section">
            <h3>Данные запроса</h3>
            {operation.operation.requestBody?.description && <p className="field-hint">{operation.operation.requestBody.description}</p>}
            <SchemaForm document={document} schema={requestSchema} onChange={setBody} />
          </section>
        )}
        <div className="form-actions">
          <button className="button button-primary" type="submit" disabled={busy}>
            {busy ? <><span className="spinner" /> Выполняется…</> : methodLabels[operation.method]}
          </button>
          {operation.operation.responses && (
            <span className="response-hint">Формат запроса и ответа задан OpenAPI backend.</span>
          )}
        </div>
      </form>

      {error && <div className="notice notice-error" role="alert">{error}</div>}
      {success && <div className="notice notice-success" role="status">{success}</div>}
      {hasResult && (
        <section className="result-section">
          <div className="result-heading">
            <div><span className="eyebrow">Ответ сервера</span><h3>Результат операции</h3></div>
          </div>
          <ResponseView value={result} showChart={isAnalytics} />
        </section>
      )}
    </section>
  );
}

function ParameterField({
  parameter,
  document,
  value,
  onChange,
}: {
  parameter: ApiOperation["parameters"][number];
  document: OpenApiDocument;
  value: string;
  onChange: (value: string) => void;
}) {
  const schema = resolveSchema(document, parameter.schema);
  const title = parameter.name.replace(/[_-]/g, " ");
  const isDate = schema.format === "date";
  const isDateTime = schema.format === "date-time";
  return (
    <label className="field">
      <span className="field-label">{title}{parameter.required && <span className="required-mark"> *</span>}</span>
      {Array.isArray(schema.enum) ? (
        <select className="control" value={value} required={parameter.required} onChange={(event) => onChange(event.target.value)}>
          <option value="">Выберите значение</option>
          {schema.enum.map((option) => <option key={String(option)} value={String(option)}>{String(option)}</option>)}
        </select>
      ) : (
        <input
          className="control"
          type={isDate ? "date" : isDateTime ? "datetime-local" : "text"}
          inputMode={schema.type === "integer" || schema.type === "number" ? "decimal" : undefined}
          value={value}
          required={parameter.required}
          placeholder={schema.type === "array" ? "Значения через запятую" : undefined}
          onChange={(event) => onChange(event.target.value)}
        />
      )}
      {parameter.description && <span className="field-hint">{parameter.description}</span>}
    </label>
  );
}

function requiresConfirmation(operation: ApiOperation): boolean {
  if (operation.method === "delete") return true;
  return /(pay|payment|оплат|close|closing|закры|finish)/i.test(
    `${operation.operation.summary ?? ""} ${operation.path}`,
  );
}

function confirmationMessage(operation: ApiOperation): string {
  if (operation.method === "delete") {
    return "Подтвердить удаление? Backend проверит бизнес-ограничения операции.";
  }
  if (/(pay|payment|оплат)/i.test(`${operation.operation.summary ?? ""} ${operation.path}`)) {
    return "Подтвердить оплату? Операция может быть необратимой.";
  }
  return "Подтвердить закрытие? Backend проверит бизнес-ограничения операции.";
}
