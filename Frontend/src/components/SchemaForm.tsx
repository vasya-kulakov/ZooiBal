import { useState } from "react";
import type { JsonSchema, OpenApiDocument } from "../api/types";
import { resolveSchema } from "../api/openapi";

export type FormValue = string | boolean | RawNumber | RawJson | FormObject | undefined;
export interface FormObject {
  [key: string]: FormValue;
}
interface RawNumber {
  __openapiRawNumber: string;
}
interface RawJson {
  __openapiRawJson: string;
}

const numberPattern = /^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?$/;

interface SchemaFormProps {
  document: OpenApiDocument;
  schema: JsonSchema;
  onChange: (value: FormValue) => void;
}

export function SchemaForm({ document, schema, onChange }: SchemaFormProps) {
  const [values, setValues] = useState<FormObject>({});
  const resolved = resolveSchema(document, schema);
  const properties = resolved.properties ?? {};
  const required = new Set(resolved.required ?? []);

  if (resolved.oneOf?.length || resolved.anyOf?.length) {
    return (
      <label className="field">
        <span className="field-label">Тело запроса в JSON</span>
        <textarea
          className="json-editor"
          rows={8}
          placeholder='Выберите вариант по схеме backend, например: {"field": "value"}'
          onChange={(event) => {
            const raw = event.target.value;
            onChange(raw.trim() ? { __openapiRawJson: raw } : undefined);
          }}
        />
        <span className="field-hint">У схемы несколько допустимых вариантов; отправьте соответствующий JSON целиком.</span>
      </label>
    );
  }

  function update(name: string, value: FormValue) {
    const next = { ...values, [name]: value };
    if (value === undefined) delete next[name];
    setValues(next);
    onChange(next);
  }

  if (!Object.keys(properties).length) {
    return (
      <label className="field">
        <span className="field-label">Тело запроса в JSON</span>
        <textarea
          className="json-editor"
          rows={8}
          placeholder='Введите JSON, например: {"field": "value"}'
          onChange={(event) => {
            const raw = event.target.value;
            onChange(raw.trim() ? { __openapiRawJson: raw } : undefined);
          }}
        />
        <span className="field-hint">Структура и типы полей берутся из OpenAPI backend.</span>
      </label>
    );
  }

  return (
    <div className="schema-fields">
      {Object.entries(properties).map(([name, propertySchema]) => (
        <SchemaField
          key={name}
          document={document}
          name={name}
          schema={propertySchema}
          required={required.has(name)}
          value={values[name]}
          onChange={(value) => update(name, value)}
        />
      ))}
    </div>
  );
}

interface SchemaFieldProps {
  document: OpenApiDocument;
  name: string;
  schema: JsonSchema;
  required: boolean;
  value: FormValue;
  onChange: (value: FormValue) => void;
}

function SchemaField({ document, name, schema, required, value, onChange }: SchemaFieldProps) {
  const resolved = resolveSchema(document, schema);
  const title = resolved.title || humanize(name);
  const description = resolved.description;
  const properties = resolved.properties;
  const isObject = resolved.type === "object" || Boolean(properties);

  if (resolved.oneOf?.length || resolved.anyOf?.length) {
    const raw = isRawJson(value) ? value.__openapiRawJson : "";
    return (
      <label className="field">
        <span className="field-label">{title}{required && <RequiredMark />}</span>
        <textarea
          className="json-editor"
          rows={5}
          value={raw}
          placeholder="Введите JSON для одного из вариантов схемы"
          required={required}
          onChange={(event) => onChange(event.target.value.trim() ? { __openapiRawJson: event.target.value } : undefined)}
        />
        {description && <span className="field-hint">{description}</span>}
      </label>
    );
  }

  if (isObject && properties) {
    const objectValue = isFormObject(value) ? value : {};
    const requiredFields = new Set(resolved.required ?? []);
    return (
      <fieldset className="nested-fields">
        <legend>{title}{required && <RequiredMark />}</legend>
        {description && <p className="field-hint">{description}</p>}
        {Object.entries(properties).map(([childName, childSchema]) => (
          <SchemaField
            key={childName}
            document={document}
            name={childName}
            schema={childSchema}
            required={requiredFields.has(childName)}
            value={objectValue[childName]}
            onChange={(childValue) => {
              const next = { ...objectValue, [childName]: childValue };
              if (childValue === undefined) delete next[childName];
              onChange(next);
            }}
          />
        ))}
      </fieldset>
    );
  }

  if (resolved.type === "boolean") {
    return (
      <label className="field field-checkbox">
        <input
          type="checkbox"
          checked={typeof value === "boolean" ? value : false}
          onChange={(event) => onChange(event.target.checked)}
        />
        <span>
          {title}{required && <RequiredMark />}
          {description && <small className="field-hint">{description}</small>}
        </span>
      </label>
    );
  }

  if (Array.isArray(resolved.enum)) {
    const enumValue = isRawNumber(value)
      ? value.__openapiRawNumber
      : typeof value === "boolean" ? String(value)
        : typeof value === "string" ? value : "";
    return (
      <label className="field">
        <span className="field-label">{title}{required && <RequiredMark />}</span>
        <select
          className="control"
          value={enumValue}
          required={required}
          onChange={(event) => {
            const selected = event.target.value;
            if (!selected) {
              onChange(undefined);
            } else if (resolved.type === "number" || resolved.type === "integer") {
              onChange({ __openapiRawNumber: selected });
            } else if (resolved.type === "boolean") {
              onChange(selected === "true");
            } else {
              onChange(selected);
            }
          }}
        >
          <option value="">Выберите значение</option>
          {resolved.enum.map((option) => (
            <option key={String(option)} value={String(option)}>{String(option)}</option>
          ))}
        </select>
        {description && <span className="field-hint">{description}</span>}
      </label>
    );
  }

  if (resolved.type === "array") {
    const raw = isRawJson(value) ? value.__openapiRawJson : "";
    return (
      <label className="field">
        <span className="field-label">{title}{required && <RequiredMark />}</span>
        <textarea
          className="control json-array-input"
          rows={3}
          value={raw}
          placeholder={resolved.items?.type === "string" ? '["значение"]' : "[...]"}
          required={required}
          onChange={(event) => onChange(event.target.value.trim() ? { __openapiRawJson: event.target.value } : undefined)}
        />
        {description && <span className="field-hint">{description}</span>}
      </label>
    );
  }

  const numeric = resolved.type === "number" || resolved.type === "integer";
  const inputValue = numeric && isRawNumber(value)
    ? value.__openapiRawNumber
    : typeof value === "string" ? value : "";
  const inputType = resolved.format === "date" ? "date"
    : resolved.format === "date-time" ? "datetime-local"
      : "text";

  return (
    <label className="field">
      <span className="field-label">{title}{required && <RequiredMark />}</span>
      <input
        className="control"
        type={inputType}
        inputMode={numeric ? "decimal" : undefined}
        value={inputValue}
        required={required}
        placeholder={resolved.format === "date-time" ? "ГГГГ-ММ-ДД чч:мм" : undefined}
        onChange={(event) => {
          const next = event.target.value;
          if (!next) onChange(undefined);
          else if (numeric) onChange({ __openapiRawNumber: next });
          else onChange(next);
        }}
      />
      {description && <span className="field-hint">{description}</span>}
    </label>
  );
}

export function validateSchemaValue(
  value: FormValue,
  schema: JsonSchema,
  document: OpenApiDocument,
  required = false,
): void {
  const resolved = resolveSchema(document, schema);
  if (value === undefined) {
    if (required && resolved.type !== "object" && !resolved.properties) {
      throw new Error("Заполните тело запроса.");
    }
    if (resolved.type === "object" || resolved.properties) {
      validateObject({}, resolved, document);
    }
    return;
  }
  if (isRawJson(value)) {
    const parsed = parseJson(value.__openapiRawJson);
    if (resolved.type === "array" && !Array.isArray(parsed)) {
      throw new Error("Введите массив JSON.");
    }
    if (resolved.type === "object" && (typeof parsed !== "object" || parsed === null || Array.isArray(parsed))) {
      throw new Error("Введите объект JSON.");
    }
    return;
  }
  if (isRawNumber(value) && !numberPattern.test(value.__openapiRawNumber)) {
    throw new Error("Введите корректное число.");
  }
  if (resolved.type === "object" || resolved.properties) {
    validateObject(isFormObject(value) ? value : {}, resolved, document);
  }
}

function validateObject(
  value: FormObject,
  schema: JsonSchema,
  document: OpenApiDocument,
): void {
  const properties = schema.properties ?? {};
  const required = new Set(schema.required ?? []);
  for (const [name, propertySchema] of Object.entries(properties)) {
    const fieldValue = value[name];
    const resolvedProperty = resolveSchema(document, propertySchema);
    if (required.has(name) && fieldValue === undefined && resolvedProperty.type !== "boolean") {
      throw new Error(`Заполните обязательное поле «${propertySchema.title || humanize(name)}».`);
    }
    if (fieldValue !== undefined) {
      validateSchemaValue(fieldValue, propertySchema, document, required.has(name));
    }
  }
}

export function serializeSchemaValue(value: FormValue, schema: JsonSchema, document: OpenApiDocument): string {
  const resolved = resolveSchema(document, schema);
  if (value && isRawJson(value)) {
    parseJson(value.__openapiRawJson);
    return value.__openapiRawJson;
  }
  if (resolved.type === "object" || resolved.properties) {
    const values = isFormObject(value) ? value : {};
    const properties = resolved.properties ?? {};
    const required = new Set(resolved.required ?? []);
    const entries = Object.entries(values).flatMap(([key, childValue]) => {
      if (childValue === undefined || (childValue === "" && !required.has(key))) return [];
      const childSchema = properties[key] ?? {};
      return [`${JSON.stringify(key)}:${serializeSchemaValue(childValue, childSchema, document)}`];
    });
    for (const key of required) {
      if (values[key] === undefined && resolveSchema(document, properties[key]).type === "boolean") {
        entries.push(`${JSON.stringify(key)}:false`);
      }
    }
    return `{${entries.join(",")}}`;
  }
  if (value === undefined) return "null";
  if (typeof value === "boolean" || typeof value === "string") return JSON.stringify(value) ?? "null";
  if (isRawNumber(value)) {
    if (!numberPattern.test(value.__openapiRawNumber)) {
      throw new Error("Введите корректное число.");
    }
    return value.__openapiRawNumber;
  }
  if (isRawJson(value)) {
    parseJson(value.__openapiRawJson);
    return value.__openapiRawJson;
  }
  return "null";
}

function RequiredMark() {
  return <span className="required-mark" aria-label="обязательное поле"> *</span>;
}

function humanize(value: string): string {
  return value
    .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .replace(/[_-]+/g, " ")
    .replace(/^./, (character) => character.toLocaleUpperCase("ru"));
}

function parseJson(value: string): unknown {
  try {
    return JSON.parse(value);
  } catch {
    throw new Error("Проверьте синтаксис JSON в поле запроса.");
  }
}

function isFormObject(value: FormValue): value is FormObject {
  return typeof value === "object" && value !== null && !isRawNumber(value) && !isRawJson(value);
}

function isRawNumber(value: FormValue): value is RawNumber {
  return typeof value === "object" && value !== null && "__openapiRawNumber" in value;
}

function isRawJson(value: FormValue): value is RawJson {
  return typeof value === "object" && value !== null && "__openapiRawJson" in value;
}
