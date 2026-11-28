import { useEffect, useMemo, useRef, useState } from "react";
import { useQueries, useQuery } from "@tanstack/react-query";
import { Link, NavLink, Route, Routes, useParams, useSearchParams } from "react-router-dom";
import { apiBaseUrl, apiClient, getApiErrorMessage, loadOpenApiDocument } from "./api/client";
import { buildSections } from "./api/openapi";
import type { ApiOperation, AppSection } from "./api/types";
import { OperationPanel } from "./components/OperationPanel";

export default function App() {
  const [collapsed, setCollapsed] = useState(false);
  const [search, setSearch] = useState("");
  const searchInput = useRef<HTMLInputElement>(null);
  const contractQuery = useQuery({
    queryKey: ["openapi"],
    queryFn: loadOpenApiDocument,
  });
  const sections = useMemo(
    () => contractQuery.data ? buildSections(contractQuery.data) : [],
    [contractQuery.data],
  );
  const operationsCount = sections.reduce((total, section) => total + section.operations.length, 0);

  useEffect(() => {
    function handleShortcut(event: KeyboardEvent) {
      if ((event.ctrlKey || event.metaKey) && event.key.toLocaleLowerCase() === "k") {
        event.preventDefault();
        searchInput.current?.focus();
      }
    }
    window.addEventListener("keydown", handleShortcut);
    return () => window.removeEventListener("keydown", handleShortcut);
  }, []);

  return (
    <div className={`app-shell${collapsed ? " sidebar-collapsed" : ""}`}>
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark"><span>z</span></div>
          {!collapsed && <div className="brand-copy"><strong>ZooiBal</strong><span>ЗООПАРК · СИСТЕМА</span></div>}
        </div>
        <button className="sidebar-toggle" type="button" onClick={() => setCollapsed(!collapsed)} aria-label={collapsed ? "Развернуть меню" : "Свернуть меню"}>
          {collapsed ? "›" : "‹"}
        </button>
        <nav className="main-nav" aria-label="Основная навигация">
          <span className="nav-caption">{!collapsed && "РАБОЧЕЕ ПРОСТРАНСТВО"}</span>
          <NavLink to="/" end className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
            <span className="nav-icon">⌂</span>{!collapsed && <span>Обзор</span>}
          </NavLink>
          <span className="nav-caption section-caption">{!collapsed && "РАЗДЕЛЫ СИСТЕМЫ"}</span>
          {sections.map((section) => (
            <NavLink key={section.key} to={`/section/${section.key}`} className={({ isActive }) => `nav-link${isActive ? " active" : ""}`} title={collapsed ? section.title : undefined}>
              <span className="nav-icon">{section.title.slice(0, 1)}</span>
              {!collapsed && <><span className="nav-link-title">{section.title}</span><span className="nav-count">{section.operations.length}</span></>}
            </NavLink>
          ))}
        </nav>
        {!collapsed && (
          <div className="sidebar-footer">
            <span className={`connection-dot ${contractQuery.isSuccess ? "connected" : contractQuery.isError ? "disconnected" : ""}`} />
            <span>{contractQuery.isSuccess ? "Связь с backend" : contractQuery.isError ? "Backend недоступен" : "Подключение…"}</span>
          </div>
        )}
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb"><span>ZooiBal</span><span className="breadcrumb-separator">/</span><strong>{getCurrentTitle(sections)}</strong></div>
          <div className="topbar-actions">
            <label className="global-search">
              <span className="search-icon">⌕</span>
              <input ref={searchInput} value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Найти операцию…" aria-label="Найти операцию" />
              <kbd>Ctrl K</kbd>
            </label>
            <button className="icon-button" type="button" title="Обновить OpenAPI" onClick={() => void contractQuery.refetch()} disabled={contractQuery.isFetching}>
              {contractQuery.isFetching ? <span className="spinner spinner-dark" /> : "↻"}
            </button>
            <div className="user-avatar" title="Администратор">А</div>
          </div>
        </header>

        <div className="content-area">
          {contractQuery.isLoading && <LoadingState />}
          {contractQuery.isError && <ConnectionState message={getApiErrorMessage(contractQuery.error)} onRetry={() => void contractQuery.refetch()} />}
          {contractQuery.data && (
            <Routes>
              <Route path="/" element={<Dashboard sections={sections} operationsCount={operationsCount} title={contractQuery.data.info?.title} />} />
              <Route path="/section/:sectionKey" element={<SectionPage sections={sections} operationSearch={search} document={contractQuery.data} />} />
              <Route path="*" element={<NotFound sections={sections} />} />
            </Routes>
          )}
        </div>
      </main>
    </div>
  );
}

function Dashboard({ sections, operationsCount, title }: { sections: AppSection[]; operationsCount: number; title?: string }) {
  const targets = useMemo(() => getDashboardTargets(sections), [sections]);
  const stats = useQueries({
    queries: targets.map((target) => ({
      queryKey: ["dashboard-count", target.operation.path],
      queryFn: async () => (await apiClient.get<unknown>(target.operation.path)).data,
      staleTime: 60_000,
    })),
  });
  return (
    <div className="page dashboard-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">ПАНЕЛЬ УПРАВЛЕНИЯ</span>
          <h1>Добро пожаловать</h1>
          <p>Рабочее пространство информационной системы зоопарка.</p>
        </div>
        <span className="live-pill"><span /> Backend подключён</span>
      </div>
      <section className="welcome-panel">
        <div className="welcome-copy">
          <span className="welcome-label">ZOOBAL · ADMIN</span>
          <h2>Все процессы зоопарка —<br />в одном месте.</h2>
          <p>Работайте с данными через существующие маршруты backend. Поля и методы загружены из его OpenAPI-контракта.</p>
          <Link className="button button-light" to="/section/buildings">Открыть разделы <span>→</span></Link>
        </div>
        <div className="welcome-art" aria-hidden="true">
          <div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" />
          <div className="art-leaf leaf-one">⌁</div><div className="art-leaf leaf-two">⌁</div>
          <div className="art-circle"><span>zb</span></div>
          <div className="art-spark spark-one">✦</div><div className="art-spark spark-two">✦</div>
        </div>
      </section>
      <div className="metric-grid">
        {targets.map((target, index) => {
          const query = stats[index];
          const count = Array.isArray(query.data) ? query.data.length : undefined;
          const value = query.isPending ? "…" : count === undefined ? "—" : String(count);
          const note = query.isError
            ? getApiErrorMessage(query.error)
            : count === undefined && !query.isPending
              ? "Backend вернул не список"
              : "По данным Backend";
          return <MetricCard key={target.key} label={target.title} value={value} note={note} icon={target.icon} tone={target.tone} />;
        })}
      </div>
      <div className="dashboard-lower">
        <section className="panel section-overview">
          <div className="panel-heading"><div><span className="eyebrow">РАБОЧИЕ РАЗДЕЛЫ</span><h2>Перейти к разделу</h2></div><span className="panel-count">{sections.length} разделов</span></div>
          <div className="section-grid">
            {sections.map((section) => (
              <Link to={`/section/${section.key}`} className="section-card" key={section.key}>
                <span className={`section-card-icon icon-${section.key}`}>{section.title.slice(0, 1)}</span>
                <span className="section-card-content"><strong>{section.title}</strong><small>{section.operations.length} API-операций</small></span>
                <span className="section-arrow">↗</span>
              </Link>
            ))}
          </div>
        </section>
        <aside className="panel backend-panel">
          <div className="panel-heading"><div><span className="eyebrow">СОСТОЯНИЕ СИСТЕМЫ</span><h2>Backend API</h2></div><span className="status-icon">✓</span></div>
          <div className="backend-status"><span className="connection-dot connected" /><strong>Подключение активно</strong></div>
          <p className="backend-description">{title || "FastAPI"} · {sections.length} разделов и {operationsCount} маршрутов из `/openapi.json`.</p>
          <div className="backend-meta"><span>Адрес API</span><code>{apiBaseUrl || "Vite proxy → localhost:8000"}</code></div>
          <div className="backend-note"><span>i</span><p>Показатели данных не подменяются демо-значениями. Все списки и изменения загружаются из действующего API.</p></div>
        </aside>
      </div>
      <footer className="app-footer">ZooiBal · клиентская система управления зоопарком</footer>
    </div>
  );
}

interface DashboardTarget {
  key: string;
  title: string;
  suffix: string;
  icon: string;
  tone: string;
  operation: ApiOperation;
}

function getDashboardTargets(sections: AppSection[]): DashboardTarget[] {
  const definitions = [
    { key: "animals", section: "animals", title: "Животные", suffix: "/animals", icon: "♧", tone: "mint" },
    { key: "visitors", section: "visitors", title: "Посетители", suffix: "/visitors", icon: "◉", tone: "blue" },
    { key: "departments", section: "departments", title: "Подразделения", suffix: "/departments", icon: "▦", tone: "lavender" },
    { key: "buildings", section: "buildings", title: "Здания", suffix: "/building", icon: "⌂", tone: "peach" },
    { key: "visits", section: "visits", title: "Сеансы посещения", suffix: "/visits", icon: "↗", tone: "mint" },
  ];

  return definitions.flatMap((definition) => {
    const section = sections.find((item) => item.key === definition.section);
    const operation = section?.operations.find((candidate) =>
      candidate.method === "get"
      && candidate.path.replace(/\/+$/, "").endsWith(definition.suffix)
      && !candidate.parameters.some((parameter) => parameter.in === "path" && parameter.required)
      && !candidate.parameters.some((parameter) => parameter.in === "query" && parameter.required),
    );
    return operation ? [{ ...definition, operation }] : [];
  });
}

function MetricCard({ label, value, note, icon, tone }: { label: string; value: string; note: string; icon: string; tone: string }) {
  return (
    <article className="metric-card">
      <div className={`metric-icon ${tone}`}>{icon}</div>
      <span className="metric-label">{label}</span>
      <strong className="metric-value">{value}</strong>
      <span className="metric-note">{note}</span>
    </article>
  );
}

function SectionPage({ sections, operationSearch, document }: { sections: AppSection[]; operationSearch: string; document: import("./api/types").OpenApiDocument }) {
  const { sectionKey } = useParams();
  const [searchParams, setSearchParams] = useSearchParams();
  const section = sections.find((item) => item.key === sectionKey);
  const selectedId = searchParams.get("operation");
  const filteredOperations = useMemo(() => {
    if (!section) return [];
    const query = operationSearch.trim().toLocaleLowerCase("ru");
    if (!query) return section.operations;
    return section.operations.filter((operation) => `${operation.operation.summary ?? ""} ${operation.path} ${operation.method}`.toLocaleLowerCase("ru").includes(query));
  }, [section, operationSearch]);
  const selectedOperation = section?.operations.find((operation) => operation.id === selectedId);

  if (!section) return <NotFound sections={sections} />;

  function chooseOperation(operation: ApiOperation) {
    setSearchParams({ operation: operation.id });
  }

  return (
    <div className="page section-page">
      <div className="page-heading section-page-heading">
        <div><span className="eyebrow">УПРАВЛЕНИЕ ДАННЫМИ</span><h1>{section.title}</h1><p>{section.description}</p></div>
        <span className="route-count">{section.operations.length}<small>операций API</small></span>
      </div>
      <div className={`section-workspace${selectedOperation ? " has-operation" : ""}`}>
        <section className="panel operation-list-panel">
          <div className="panel-heading operation-list-heading">
            <div><span className="eyebrow">МАРШРУТЫ BACKEND</span><h2>Операции</h2></div>
            <span className="panel-count">{filteredOperations.length}</span>
          </div>
          <div className="operation-list">
            {filteredOperations.map((operation) => (
              <button
                type="button"
                key={operation.id}
                className={`operation-list-item${selectedId === operation.id ? " selected" : ""}`}
                onClick={() => chooseOperation(operation)}
              >
                <span className={`method-badge method-${operation.method}`}>{operation.method.toUpperCase()}</span>
                <span className="operation-list-copy">
                  <strong>{operation.operation.summary || operation.path}</strong>
                  <code>{operation.path}</code>
                </span>
                <span className="operation-chevron">›</span>
              </button>
            ))}
            {filteredOperations.length === 0 && <div className="list-empty">Подходящих операций не найдено.</div>}
          </div>
          <div className="operation-list-footer">Маршруты и схемы соответствуют OpenAPI backend.</div>
        </section>
        {selectedOperation ? (
          <OperationPanel document={document} operation={selectedOperation} sectionKey={section.key} />
        ) : (
          <section className="panel operation-placeholder">
            <div className="placeholder-icon">↙</div>
            <h2>Выберите операцию</h2>
            <p>Слева отображаются действующие маршруты {section.title.toLocaleLowerCase("ru")}. Выберите нужный маршрут, чтобы заполнить форму и получить данные из backend.</p>
            <div className="placeholder-tip"><span>i</span>Ограничения и валидация выполняются сервером.</div>
          </section>
        )}
      </div>
    </div>
  );
}

function LoadingState() {
  return (
    <div className="page">
      <div className="skeleton skeleton-heading" />
      <div className="skeleton-metrics">{[1, 2, 3, 4, 5].map((item) => <div key={item} className="skeleton skeleton-card" />)}</div>
      <div className="skeleton skeleton-panel" />
      <p className="loading-caption"><span className="spinner spinner-dark" /> Загрузка контракта backend…</p>
    </div>
  );
}

function ConnectionState({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="connection-state">
      <div className="connection-illustration">!</div>
      <span className="eyebrow">НЕТ СВЯЗИ</span>
      <h1>Не удалось подключиться к Backend</h1>
      <p>{message}</p>
      <div className="connection-instructions">
        <strong>Проверьте перед повтором</strong>
        <span>1. Запущен ли FastAPI на `http://localhost:8000`.</span>
        <span>2. Доступен ли маршрут `/openapi.json`.</span>
        <span>3. Настроен ли `VITE_API_BASE_URL` для вашего окружения.</span>
      </div>
      <button className="button button-primary" type="button" onClick={onRetry}>Повторить подключение</button>
    </div>
  );
}

function NotFound({ sections }: { sections: AppSection[] }) {
  return (
    <div className="not-found">
      <span className="eyebrow">404 · СТРАНИЦА НЕ НАЙДЕНА</span>
      <h1>Такого раздела нет</h1>
      <p>Выберите функциональный раздел из навигации.</p>
      <div className="not-found-links">{sections.slice(0, 4).map((section) => <Link key={section.key} to={`/section/${section.key}`}>{section.title} →</Link>)}</div>
    </div>
  );
}

function getCurrentTitle(sections: AppSection[]): string {
  if (window.location.pathname === "/") return "Обзор";
  const key = window.location.pathname.split("/")[2];
  return sections.find((section) => section.key === key)?.title ?? "Раздел";
}
