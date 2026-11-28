import { useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

interface ResponseViewProps {
  value: unknown;
  showChart: boolean;
}

export function ResponseView({ value, showChart }: ResponseViewProps) {
  const rows = Array.isArray(value) ? value.filter(isRecord) : [];
  const columns = useMemo(() => [...new Set(rows.flatMap((row) => Object.keys(row)))], [rows]);
  const numericColumns = useMemo(
    () => columns.filter((column) => rows.some((row) => typeof row[column] === "number")),
    [columns, rows],
  );
  const [metric, setMetric] = useState("");

  if (Array.isArray(value) && rows.length) {
    const activeMetric = metric && numericColumns.includes(metric) ? metric : numericColumns[0];
    const labelColumn = columns.find((column) => column !== activeMetric && rows.some((row) => row[column] !== null));
    const chartData = activeMetric
      ? rows.slice(0, 100).map((row, index) => ({
          label: labelColumn ? String(row[labelColumn] ?? index + 1) : String(index + 1),
          value: typeof row[activeMetric] === "number" ? row[activeMetric] : null,
        }))
      : [];

    return (
      <div className="response-stack">
        {showChart && activeMetric && (
          <section className="chart-card" aria-label="График по данным API">
            <div className="chart-heading">
              <div>
                <h3>График по данным API</h3>
                <p>Показаны только числовые значения, уже возвращённые сервером.</p>
              </div>
              <label className="chart-select">
                <span>Показатель</span>
                <select value={activeMetric} onChange={(event) => setMetric(event.target.value)}>
                  {numericColumns.map((column) => <option key={column} value={column}>{column}</option>)}
                </select>
              </label>
            </div>
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 12, left: 0, bottom: 30 }}>
                  <CartesianGrid stroke="#e8eef0" vertical={false} />
                  <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#718096" }} angle={-20} textAnchor="end" />
                  <YAxis tick={{ fontSize: 11, fill: "#718096" }} />
                  <Tooltip />
                  <Bar dataKey="value" name={activeMetric} fill="#149b8a" radius={[5, 5, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>
        )}
        {showChart && !activeMetric && (
          <div className="notice notice-muted">Для этой выборки сервер не вернул числовых полей для графика.</div>
        )}
        <DataTable rows={rows} columns={columns} />
      </div>
    );
  }

  if (Array.isArray(value) && value.length === 0) {
    return <div className="empty-response"><span className="empty-icon">0</span><strong>Данных нет</strong><span>Backend вернул пустую выборку.</span></div>;
  }

  if (isRecord(value)) {
    const entries = Object.entries(value);
    if (entries.length && entries.every(([, item]) => !isRecord(item) && !Array.isArray(item))) {
      return (
        <div className="table-scroll">
          <table className="data-table key-value-table">
            <tbody>{entries.map(([key, item]) => (
              <tr key={key}><th>{key}</th><td>{formatValue(item)}</td></tr>
            ))}</tbody>
          </table>
        </div>
      );
    }
  }

  if (value === null || value === undefined || value === "") {
    return <div className="notice notice-success">Операция выполнена. Backend не вернул тело ответа.</div>;
  }

  return <pre className="json-output">{JSON.stringify(value, null, 2)}</pre>;
}

function DataTable({ rows, columns }: { rows: Record<string, unknown>[]; columns: string[] }) {
  const [filter, setFilter] = useState("");
  const [sort, setSort] = useState<{ column: string; descending: boolean }>();
  const [page, setPage] = useState(0);
  const pageSize = 25;
  const filteredRows = rows.filter((row) =>
    columns.some((column) => formatValue(row[column]).toLocaleLowerCase("ru").includes(filter.toLocaleLowerCase("ru"))),
  );
  const sortedRows = sort
    ? [...filteredRows].sort((left, right) => {
        const comparison = formatValue(left[sort.column]).localeCompare(formatValue(right[sort.column]), "ru", { numeric: true, sensitivity: "base" });
        return sort.descending ? -comparison : comparison;
      })
    : filteredRows;
  const pageCount = Math.max(1, Math.ceil(sortedRows.length / pageSize));
  const currentPage = Math.min(page, pageCount - 1);
  const visibleRows = sortedRows.slice(currentPage * pageSize, (currentPage + 1) * pageSize);

  return (
    <div className="table-card">
      <label className="table-filter">
        <span>Поиск в выборке</span>
        <input
          value={filter}
          onChange={(event) => {
            setFilter(event.target.value);
            setPage(0);
          }}
          placeholder="Фильтр по загруженным данным"
        />
      </label>
      <div className="table-scroll">
        <table className="data-table">
          <thead><tr>{columns.map((column) => (
            <th key={column}>
              <button
                type="button"
                className="sort-button"
                onClick={() => {
                  setSort((current) => current?.column === column
                    ? { column, descending: !current.descending }
                    : { column, descending: false });
                  setPage(0);
                }}
              >
                {column}{sort?.column === column && <span>{sort.descending ? " ↓" : " ↑"}</span>}
              </button>
            </th>
          ))}</tr></thead>
          <tbody>
            {visibleRows.map((row, index) => (
              <tr key={String(row.id ?? row.ID ?? currentPage * pageSize + index)}>
                {columns.map((column) => <td key={column}>{formatValue(row[column])}</td>)}
              </tr>
            ))}
            {visibleRows.length === 0 && <tr><td className="table-empty-cell" colSpan={columns.length}>Совпадений нет.</td></tr>}
          </tbody>
        </table>
      </div>
      <div className="table-pagination">
        <span>{sortedRows.length ? `${currentPage * pageSize + 1}–${Math.min((currentPage + 1) * pageSize, sortedRows.length)} из ${sortedRows.length}` : "Нет строк"}</span>
        <div>
          <button type="button" disabled={currentPage === 0} onClick={() => setPage(currentPage - 1)}>Назад</button>
          <button type="button" disabled={currentPage >= pageCount - 1} onClick={() => setPage(currentPage + 1)}>Далее</button>
        </div>
      </div>
    </div>
  );
}

function formatValue(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (typeof value === "boolean") return value ? "Да" : "Нет";
  if (typeof value === "object") return JSON.stringify(value) ?? String(value);
  return String(value);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
