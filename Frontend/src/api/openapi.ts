import type {
  ApiOperation,
  AppSection,
  HttpMethod,
  JsonSchema,
  OpenApiDocument,
  OpenApiOperation,
  OpenApiParameter,
  OpenApiPathItem,
} from "./types";

const methodNames: HttpMethod[] = ["get", "post", "put", "patch", "delete"];

const sectionDefinitions = [
  { key: "buildings", title: "Здания", description: "Здания и расположенные в них подразделения." },
  { key: "departments", title: "Подразделения", description: "Подразделения, сотрудники и руководители." },
  { key: "employees", title: "Сотрудники", description: "Сотрудники и их специализации." },
  { key: "establishments", title: "Предприятия и каталог", description: "Предприятия услуг и их позиции каталога." },
  { key: "catalog", title: "Общий каталог", description: "Общие позиции товаров и услуг." },
  { key: "visitors", title: "Посетители", description: "Карточки посетителей." },
  { key: "groups", title: "Группы", description: "Группы посетителей и их состав." },
  { key: "visits", title: "Сеансы посещения", description: "Создание, просмотр и закрытие сеансов." },
  { key: "movements", title: "Перемещения", description: "Входы и выходы из подразделений в рамках сеанса." },
  { key: "medical", title: "Медицинские записи", description: "Медицинская история животных." },
  { key: "feeding", title: "Кормление животных", description: "История кормления животных." },
  { key: "animals", title: "Животные и виды", description: "Карточки животных и справочник видов." },
  { key: "service-receipts", title: "Сервисные чеки", description: "Позиции, суммы и оплата сервисных чеков." },
  { key: "zoo-receipts", title: "Чеки посещений", description: "Чеки посещений и связанные скидки." },
  { key: "refunds", title: "Возвраты", description: "Создание и просмотр возвратов." },
  { key: "accruals", title: "Начисления", description: "Начисления предприятиям." },
  { key: "remittances", title: "Перечисления", description: "Перечисления по начислениям." },
  { key: "analytics", title: "Аналитика", description: "Данные из аналитических представлений Backend." },
  { key: "other", title: "Дополнительные маршруты", description: "Маршруты Backend, не отнесённые к основным разделам." },
] as const;

export function buildSections(document: OpenApiDocument): AppSection[] {
  const operations: ApiOperation[] = [];

  for (const [path, pathItem] of Object.entries(document.paths ?? {})) {
    for (const method of methodNames) {
      const candidate = pathItem[method];
      if (!isOperation(candidate)) continue;
      const operation = candidate;
      const parameters = mergeParameters(pathItem, operation);
      operations.push({
        id: `${method.toUpperCase()} ${path}`,
        method,
        path,
        operation,
        parameters,
      });
    }
  }

  return sectionDefinitions.map((section) => ({
    ...section,
    operations: operations.filter((operation) => classifyOperation(operation) === section.key),
  })).filter((section) => section.operations.length > 0);
}

export function resolveSchema(document: OpenApiDocument, schema?: JsonSchema): JsonSchema {
  if (!schema) return {};
  const resolvedRef = schema.$ref ? resolveReference(document, schema.$ref) : {};
  const allOf = schema.allOf?.reduce<JsonSchema>(
    (merged, part) => mergeSchemaParts(merged, resolveSchema(document, part)),
    {},
  ) ?? {};
  const oneOf = schema.oneOf ?? resolvedRef.oneOf;
  const anyOf = schema.anyOf ?? resolvedRef.anyOf;
  const hasVariants = Boolean(oneOf?.length || anyOf?.length);
  return {
    ...mergeSchemaParts(resolvedRef, allOf, schema),
    $ref: undefined,
    allOf: undefined,
    oneOf: hasVariants ? oneOf : undefined,
    anyOf: hasVariants ? anyOf : undefined,
  };
}

function mergeSchemaParts(...schemas: JsonSchema[]): JsonSchema {
  const properties = Object.assign({}, ...schemas.map((part) => part.properties ?? {}));
  const required = [...new Set(schemas.flatMap((part) => part.required ?? []))];
  return {
    ...schemas.reduce<JsonSchema>((merged, part) => ({ ...merged, ...part }), {}),
    properties: Object.keys(properties).length ? properties : undefined,
    required: required.length ? required : undefined,
  };
}

function resolveReference(document: OpenApiDocument, reference: string): JsonSchema {
  const prefix = "#/components/schemas/";
  if (!reference.startsWith(prefix)) return {};
  const name = reference.slice(prefix.length);
  const schema = document.components?.schemas?.[name];
  return schema ? resolveSchema(document, schema) : {};
}

function mergeParameters(
  pathItem: OpenApiPathItem,
  operation: OpenApiOperation,
): OpenApiParameter[] {
  const parameters = [
    ...(Array.isArray(pathItem.parameters) ? pathItem.parameters : []),
    ...(operation.parameters ?? []),
  ];
  const unique = new Map<string, OpenApiParameter>();
  for (const parameter of parameters) {
    unique.set(`${parameter.in}:${parameter.name}`, parameter);
  }
  return [...unique.values()];
}

function classifyOperation(operation: ApiOperation): string {
  const source = `${operation.operation.tags?.join(" ")} ${operation.path} ${operation.operation.operationId ?? ""}`
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");

  const analyticsTag = operation.operation.tags?.some((tag) => tag.toLowerCase().includes("analytics"));
  if (operation.path.toLowerCase().includes("/analytics") || analyticsTag) return "analytics";
  if (containsAny(source, ["medicalrecord", "medical", "healthrecord"])) return "medical";
  if (containsAny(source, ["feedingrecord", "feeding", "animalfeeding"])) return "feeding";
  if (containsAny(source, ["departmentvisit", "departmentmovement", "movement"])) return "movements";
  if (containsAny(source, ["serviceestcatalog", "establishmentcatalog", "catalogestablishment"])) return "establishments";
  if (containsAny(source, ["serviceestablishment", "establishment"])) return "establishments";
  if (containsAny(source, ["zooreceipt"])) return "zoo-receipts";
  if (containsAny(source, ["servicereceipt"])) return "service-receipts";
  if (containsAny(source, ["remittance"])) return "remittances";
  if (containsAny(source, ["accrual"])) return "accruals";
  if (containsAny(source, ["refund"])) return "refunds";
  if (containsAny(source, ["employe", "employee", "staff"])) return "employees";
  if (containsAny(source, ["building", "buildings"])) return "buildings";
  if (containsAny(source, ["department", "departments"])) return "departments";
  if (containsAny(source, ["visitor", "visitors"])) return "visitors";
  if (containsAny(source, ["group", "groups"])) return "groups";
  if (containsAny(source, ["visit", "visits"])) return "visits";
  if (containsAny(source, ["catalog"])) return "catalog";
  if (containsAny(source, ["animal", "species"])) return "animals";
  return "other";
}

function containsAny(value: string, needles: string[]): boolean {
  return needles.some((needle) => value.includes(needle));
}

function isOperation(value: OpenApiPathItem[string]): value is OpenApiOperation {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
