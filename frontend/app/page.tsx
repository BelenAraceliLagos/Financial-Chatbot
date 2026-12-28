"use client";

import { FormEvent, PointerEvent, useCallback, useEffect, useRef, useState } from "react";
import { api, getApiError } from "@/lib/api";
import { useSessionStore } from "@/store/session";
import type { ChatMessage, ChatReply, FinancialProduct } from "@/types/api";

type Section = "overview" | "chat" | "products";

const productIdeas = [
  { title: "Crédito", subtitle: "Encuentra una cuota a tu medida", prompt: "Quiero solicitar un crédito", icon: "↗", tone: "lavender" },
  { title: "Inversión", subtitle: "Haz crecer tus ahorros", prompt: "Quiero hacer una inversión", icon: "◒", tone: "mint" },
  { title: "Seguros", subtitle: "Protege lo que más importa", prompt: "Quiero contratar un seguro", icon: "◇", tone: "peach" },
];

function money(value: number) {
  return new Intl.NumberFormat("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  }).format(value || 0);
}

function firstName(name: string) {
  return name.trim().split(/\s+/)[0] || "Hola";
}

function AuthScreen() {
  const startSession = useSessionStore((state) => state.startSession);
  const [mode, setMode] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "register") {
        await api.post("/auth/register", {
          full_name: fullName.trim(),
          email: email.trim(),
          password,
        });
      }
      const { data } = await api.post("/auth/login", {
        email: email.trim(),
        password,
      });
      startSession(data.access_token, {
        id: data.id,
        name: data.name,
        email: email.trim(),
      });
    } catch (requestError) {
      setError(getApiError(requestError));
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-shell">
      <section className="auth-story">
        <div className="brand brand-light"><span className="brand-mark">f</span> fintec<span className="brand-muted">mayor</span></div>
        <div className="story-copy">
          <span className="eyebrow eyebrow-light">TU FUTURO, A TU RITMO</span>
          <h1>Decisiones claras.<br /><em>Mejores finanzas.</em></h1>
          <p>Un espacio simple para encontrar el producto financiero que va contigo.</p>
        </div>
        <div className="story-note"><span className="online-dot" /> Conversa con nuestro asistente financiero</div>
        <div className="story-orb story-orb-one" />
        <div className="story-orb story-orb-two" />
      </section>

      <section className="auth-panel">
        <div className="auth-form-wrap">
          <div className="mobile-brand brand"><span className="brand-mark">f</span> fintec<span className="brand-muted">mayor</span></div>
          <span className="eyebrow">BIENVENIDA A TU ESPACIO</span>
          <h2>{mode === "login" ? "Qué bueno verte" : "Comienza por aquí"}</h2>
          <p className="auth-subtitle">{mode === "login" ? "Ingresa a tu cuenta para continuar." : "Crea tu cuenta y conoce tus opciones."}</p>

          <form className="auth-form" onSubmit={submit}>
            {mode === "register" && (
              <label>
                Nombre completo
                <input autoComplete="name" value={fullName} onChange={(event) => setFullName(event.target.value)} placeholder="Ej. Camila Rojas" required minLength={2} />
              </label>
            )}
            <label>
              Correo electrónico
              <input type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="nombre@correo.cl" required />
            </label>
            <label>
              Contraseña
              <input type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} value={password} onChange={(event) => setPassword(event.target.value)} placeholder="••••••••" required minLength={8} />
            </label>
            {error && <p className="form-error" role="alert">{error}</p>}
            <button className="button button-primary button-wide" disabled={loading} type="submit">
              {loading ? "Un momento..." : mode === "login" ? "Ingresar a mi cuenta" : "Crear mi cuenta"}
              {!loading && <span aria-hidden="true">→</span>}
            </button>
          </form>

          <p className="auth-switch">
            {mode === "login" ? "¿Aún no tienes cuenta?" : "¿Ya tienes cuenta?"}{" "}
            <button type="button" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
              {mode === "login" ? "Regístrate" : "Inicia sesión"}
            </button>
          </p>
          <p className="auth-legal">Tus datos se utilizan de forma segura para gestionar tu cuenta.</p>
        </div>
      </section>
    </main>
  );
}

function SignatureDialog({
  product,
  name,
  onClose,
  onSigned,
}: {
  product: FinancialProduct;
  name: string;
  onClose: () => void;
  onSigned: (url: string) => void | Promise<void>;
}) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const drawing = useRef(false);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const bounds = canvas.getBoundingClientRect();
    const ratio = window.devicePixelRatio || 1;
    canvas.width = Math.round(bounds.width * ratio);
    canvas.height = Math.round(bounds.height * ratio);
    const context = canvas.getContext("2d");
    if (context) {
      context.scale(ratio, ratio);
      context.lineWidth = 2.4;
      context.lineCap = "round";
      context.strokeStyle = "#203b33";
    }
  }, []);

  function point(event: PointerEvent<HTMLCanvasElement>) {
    const rect = event.currentTarget.getBoundingClientRect();
    return { x: event.clientX - rect.left, y: event.clientY - rect.top };
  }

  function startDrawing(event: PointerEvent<HTMLCanvasElement>) {
    const canvas = canvasRef.current;
    const context = canvas?.getContext("2d");
    if (!canvas || !context) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    const position = point(event);
    context.beginPath();
    context.moveTo(position.x, position.y);
    drawing.current = true;
  }

  function draw(event: PointerEvent<HTMLCanvasElement>) {
    if (!drawing.current) return;
    const context = canvasRef.current?.getContext("2d");
    if (!context) return;
    const position = point(event);
    context.lineTo(position.x, position.y);
    context.stroke();
  }

  function clearSignature() {
    const canvas = canvasRef.current;
    const context = canvas?.getContext("2d");
    if (!canvas || !context) return;
    context.clearRect(0, 0, canvas.width, canvas.height);
    setError("");
  }

  async function submitSignature() {
    const canvas = canvasRef.current;
    if (!canvas || !canvas.toDataURL("image/png").includes("base64,")) return;
    const signature = canvas.toDataURL("image/png");
    const emptyCanvas = document.createElement("canvas");
    emptyCanvas.width = canvas.width;
    emptyCanvas.height = canvas.height;
    if (signature === emptyCanvas.toDataURL("image/png")) {
      setError("Dibuja tu firma antes de continuar.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      const { data } = await api.post(`/signature/sign/${product.id}`, {
        signer_name: name,
        signature,
      });
      await onSigned(data.contract_url);
    } catch (requestError) {
      setError(getApiError(requestError));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="dialog-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}>
      <section className="signature-dialog" role="dialog" aria-modal="true" aria-labelledby="signature-title">
        <button className="dialog-close" type="button" onClick={onClose} aria-label="Cerrar">×</button>
        <span className="eyebrow">FIRMA ELECTRÓNICA SIMPLE</span>
        <h2 id="signature-title">Firma tu solicitud</h2>
        <p>Vas a firmar el documento de tu {product.status.toLowerCase()} por {money(product.amount)}.</p>
        <div className="signature-paper">
          <canvas
            ref={canvasRef}
            className="signature-canvas"
            aria-label="Área para dibujar la firma"
            onPointerDown={startDrawing}
            onPointerMove={draw}
            onPointerUp={() => { drawing.current = false; }}
            onPointerCancel={() => { drawing.current = false; }}
          />
          <span>Firma aquí</span>
        </div>
        <div className="signature-meta"><span>{name}</span><button type="button" onClick={clearSignature}>Borrar firma</button></div>
        {error && <p className="form-error" role="alert">{error}</p>}
        <div className="dialog-actions">
          <button className="button button-quiet" type="button" onClick={onClose}>Cancelar</button>
          <button className="button button-primary" type="button" disabled={saving} onClick={submitSignature}>
            {saving ? "Firmando..." : "Firmar y generar contrato"}
          </button>
        </div>
        <p className="signature-disclaimer">La firma se incorpora al contrato PDF generado por esta aplicación.</p>
      </section>
    </div>
  );
}

export default function Home() {
  const token = useSessionStore((state) => state.token);
  const user = useSessionStore((state) => state.user);
  const endSession = useSessionStore((state) => state.endSession);
  const [section, setSection] = useState<Section>("overview");
  const [products, setProducts] = useState<FinancialProduct[]>([]);
  const [productsError, setProductsError] = useState("");
  const [productsLoading, setProductsLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [signingProduct, setSigningProduct] = useState<FinancialProduct | null>(null);
  const [notice, setNotice] = useState("");
  const messageEndRef = useRef<HTMLDivElement>(null);

  const refreshProducts = useCallback(async () => {
    setProductsLoading(true);
    setProductsError("");
    try {
      const { data } = await api.get<FinancialProduct[]>("/credits/");
      setProducts(data);
    } catch (requestError) {
      setProductsError(getApiError(requestError));
    } finally {
      setProductsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (token) void refreshProducts();
  }, [token, refreshProducts]);

  useEffect(() => {
    messageEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, sending]);

  if (!token || !user) return <AuthScreen />;
  const currentUser = user;

  function openChat(prompt?: string) {
    setSection("chat");
    setNotice("");
    if (!messages.length) {
      setMessages([{
        id: Date.now(),
        author: "assistant",
        text: `¡Hola, ${firstName(currentUser.name)}! Soy tu asistente financiero. Puedo ayudarte a solicitar un crédito, explorar inversiones o encontrar un seguro. ¿Qué te gustaría hacer hoy?`,
      }]);
    }
    if (prompt) {
      window.setTimeout(() => void sendMessage(prompt), 0);
    }
  }

  async function sendMessage(text = draft) {
    const message = text.trim();
    if (!message || sending) return;
    setDraft("");
    setSending(true);
    setMessages((current) => [...current, { id: Date.now(), author: "user", text: message }]);
    try {
      const { data } = await api.post<ChatReply>("/chat/message", { message });
      setMessages((current) => [...current, {
        id: Date.now() + 1,
        author: "assistant",
        text: data.response,
        productId: data.credit_id,
      }]);
      if (data.credit_id) {
        setNotice("Tu solicitud quedó registrada. Puedes revisar los detalles y firmar cuando estés lista.");
        await refreshProducts();
      }
    } catch (requestError) {
      setMessages((current) => [...current, {
        id: Date.now() + 1,
        author: "assistant",
        text: getApiError(requestError),
      }]);
    } finally {
      setSending(false);
    }
  }

  async function downloadContract(product: FinancialProduct, contractUrl: string) {
    setSigningProduct(null);
    try {
      const { data } = await api.get<Blob>(contractUrl, { responseType: "blob" });
      const objectUrl = URL.createObjectURL(data);
      const anchor = document.createElement("a");
      anchor.href = objectUrl;
      anchor.download = `contrato_${product.id}.pdf`;
      anchor.click();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
      setNotice("Tu contrato está listo para descargar.");
    } catch (requestError) {
      setNotice(getApiError(requestError));
    }
    void refreshProducts();
  }

  const totalProducts = products.filter((product) => product.status !== "Rechazado").length;

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">f</span> fintec<span className="brand-muted">mayor</span></div>
        <div className="nav-label">TU ESPACIO</div>
        <nav className="side-nav" aria-label="Navegación principal">
          <button className={section === "overview" ? "nav-item active" : "nav-item"} onClick={() => setSection("overview")}><span>⌂</span> Resumen</button>
          <button className={section === "chat" ? "nav-item active" : "nav-item"} onClick={() => openChat()}><span>◌</span> Asistente</button>
          <button className={section === "products" ? "nav-item active" : "nav-item"} onClick={() => { setSection("products"); setNotice(""); }}><span>▤</span> Mis productos</button>
        </nav>
        <div className="sidebar-help">
          <div className="help-orbit">✳</div>
          <strong>¿Tienes una duda?</strong>
          <p>Estamos aquí para orientarte.</p>
          <button type="button" onClick={() => openChat()}>Conversar ahora <span>→</span></button>
        </div>
        <div className="sidebar-profile">
          <div className="avatar">{firstName(currentUser.name).slice(0, 1).toUpperCase()}</div>
          <div className="profile-copy"><strong>{currentUser.name}</strong><span>{currentUser.email}</span></div>
          <button className="logout-button" type="button" onClick={() => { endSession(); setProducts([]); setMessages([]); }} aria-label="Cerrar sesión" title="Cerrar sesión">↪</button>
        </div>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <div className="breadcrumb">Mi espacio <span>/</span> {section === "overview" ? "Resumen" : section === "chat" ? "Asistente" : "Mis productos"}</div>
          <div className="topbar-right"><span className="secure-label"><span>✓</span> Sesión segura</span><div className="avatar avatar-small">{firstName(currentUser.name).slice(0, 1).toUpperCase()}</div></div>
        </header>

        {notice && (
          <div className="notice-banner" role="status">
            <span>✓</span> {notice}
            <button type="button" onClick={() => setNotice("")} aria-label="Cerrar aviso">×</button>
          </div>
        )}

        {section === "overview" && (
          <div className="page-content">
            <div className="welcome-row">
              <div><span className="eyebrow">TU PANORAMA FINANCIERO</span><h1>Hola, {firstName(currentUser.name)} <span className="wave">✳</span></h1><p>Un buen plan empieza con una buena conversación.</p></div>
              <button className="button button-primary" onClick={() => openChat()}><span>◌</span> Hablar con el asistente</button>
            </div>

            <section className="balance-card">
              <div className="balance-copy"><span className="eyebrow eyebrow-light">PRODUCTOS ACTIVOS</span><div className="balance-number">{productsLoading ? "—" : totalProducts.toString().padStart(2, "0")}</div><p>Productos gestionados desde tu espacio</p></div>
              <div className="balance-decoration"><span className="balance-ring ring-one" /><span className="balance-ring ring-two" /><span className="balance-star">✳</span><span className="balance-caption">Tus finanzas,<br />más simples.</span></div>
              <div className="balance-footer"><span><i /> Tus datos están protegidos</span><span>FinTec Mayor <b>✳</b></span></div>
            </section>

            <section className="section-block">
              <div className="section-heading"><div><span className="eyebrow">ENCUENTRA TU CAMINO</span><h2>¿Qué te gustaría hacer?</h2></div><button className="text-link" onClick={() => openChat()}>Ver todas las opciones <span>→</span></button></div>
              <div className="product-grid">
                {productIdeas.map((idea) => <button type="button" className={`product-card ${idea.tone}`} key={idea.title} onClick={() => openChat(idea.prompt)}>
                  <span className="product-icon">{idea.icon}</span><span className="product-arrow">↗</span><strong>{idea.title}</strong><span className="product-subtitle">{idea.subtitle}</span>
                </button>)}
              </div>
            </section>

            <section className="section-block recent-block">
              <div className="section-heading"><div><span className="eyebrow">A UN VISTAZO</span><h2>Actividad reciente</h2></div><button className="text-link" onClick={() => setSection("products")}>Ver mis productos <span>→</span></button></div>
              {productsError ? <div className="empty-state"><p>{productsError}</p><button className="button button-quiet" onClick={() => void refreshProducts()}>Reintentar</button></div> :
                productsLoading ? <div className="loading-line">Cargando tus productos...</div> :
                  products.length ? <div className="recent-list">{products.slice(-3).reverse().map((product) => <ProductRow key={product.id} product={product} onSign={() => setSigningProduct(product)} onDownload={(url) => void downloadContract(product, url)} />)}</div> :
                    <div className="empty-state"><span className="empty-icon">↗</span><div><strong>Aquí aparecerán tus solicitudes</strong><p>Conversa con el asistente para explorar tus opciones.</p></div><button className="button button-quiet" onClick={() => openChat()}>Iniciar conversación</button></div>}
            </section>
            <footer className="page-footer">FinTec Mayor · Información para acompañar tus decisiones, no constituye una oferta financiera.</footer>
          </div>
        )}

        {section === "products" && (
          <div className="page-content products-page">
            <div className="welcome-row"><div><span className="eyebrow">TU HISTORIAL</span><h1>Mis productos</h1><p>Revisa el estado de tus solicitudes y contratos.</p></div><button className="button button-primary" onClick={() => openChat()}><span>+</span> Nueva solicitud</button></div>
            {productsError ? <div className="empty-state"><p>{productsError}</p><button className="button button-quiet" onClick={() => void refreshProducts()}>Reintentar</button></div> :
              productsLoading ? <div className="loading-line">Cargando tus productos...</div> :
                products.length ? <div className="product-table">{products.slice().reverse().map((product) => <ProductRow key={product.id} product={product} onSign={() => setSigningProduct(product)} onDownload={(url) => void downloadContract(product, url)} expanded />)}</div> :
                  <div className="empty-state large-empty"><span className="empty-icon">▤</span><div><strong>Aún no tienes productos</strong><p>Cuéntanos qué necesitas y te ayudaremos a encontrar una opción.</p></div><button className="button button-primary" onClick={() => openChat()}>Conocer mis opciones <span>→</span></button></div>}
            <footer className="page-footer">Tus solicitudes y contratos se muestran solo en esta sesión autenticada.</footer>
          </div>
        )}

        {section === "chat" && (
          <div className="chat-layout">
            <div className="chat-column">
              <div className="chat-heading"><div className="assistant-avatar">✳</div><div><strong>Asistente FinTec</strong><span><i /> En línea · Respuestas automatizadas</span></div><button type="button" className="chat-restart" title="Nueva conversación" onClick={() => { setMessages([{ id: Date.now(), author: "assistant", text: `¡Hola, ${firstName(currentUser.name)}! Soy tu asistente financiero. ¿Qué producto te gustaría explorar?` }]); setNotice(""); }}>↻</button></div>
              <div className="chat-messages">
                <div className="chat-day-label">HOY</div>
                {messages.map((message) => <div className={`message-row ${message.author}`} key={message.id}>
                  {message.author === "assistant" && <div className="message-avatar">✳</div>}
                  <div className="message-content"><div className="message-bubble">{message.text}</div>
                    {message.productId && products.find((product) => product.id === message.productId) && <button className="message-action" type="button" onClick={() => setSigningProduct(products.find((product) => product.id === message.productId) ?? null)}>Revisar y firmar solicitud <span>→</span></button>}
                    <time>{new Intl.DateTimeFormat("es-CL", { hour: "2-digit", minute: "2-digit" }).format(new Date(message.id))}</time>
                  </div>
                </div>)}
                {sending && <div className="message-row assistant"><div className="message-avatar">✳</div><div className="typing-indicator"><i /><i /><i /></div></div>}
                <div ref={messageEndRef} />
              </div>
              <form className="chat-composer" onSubmit={(event) => { event.preventDefault(); void sendMessage(); }}>
                <input value={draft} onChange={(event) => setDraft(event.target.value)} placeholder="Escribe tu mensaje..." aria-label="Escribe tu mensaje" disabled={sending} />
                <span className="composer-hint">No compartas contraseñas ni datos bancarios.</span>
                <button className="send-button" type="submit" aria-label="Enviar mensaje" disabled={!draft.trim() || sending}>↑</button>
              </form>
            </div>
            <aside className="chat-aside">
              <span className="eyebrow">PUEDO AYUDARTE CON</span><h3>¿Por dónde empezamos?</h3>
              <p>Elige una opción para iniciar. El asistente te guiará paso a paso.</p>
              {productIdeas.map((idea) => <button className="chat-suggestion" key={idea.title} type="button" onClick={() => void sendMessage(idea.prompt)}><span className={`suggestion-icon ${idea.tone}`}>{idea.icon}</span><span><strong>{idea.title}</strong><small>{idea.subtitle}</small></span><b>→</b></button>)}
              <div className="privacy-note"><span>♧</span><p><strong>Tu información importa</strong>Usamos tus datos para responder a tu solicitud. Nunca compartas claves personales.</p></div>
              <div className="agent-note"><span className="online-dot" /><span>Atención automatizada<br /><small>Disponible ahora</small></span></div>
            </aside>
          </div>
        )}
      </section>

      {signingProduct && <SignatureDialog product={signingProduct} name={currentUser.name} onClose={() => setSigningProduct(null)} onSigned={(url) => downloadContract(signingProduct, url)} />}
    </main>
  );
}

function ProductRow({ product, onSign, onDownload, expanded = false }: { product: FinancialProduct; onSign: () => void; onDownload: (url: string) => void; expanded?: boolean }) {
  const rejected = product.status === "Rechazado";
  const signed = product.signed === "Yes";
  const type = product.status.includes("Seguro") ? "Seguro" : product.status.includes("Inversión") ? "Inversión" : "Crédito";
  return (
    <div className={`product-row ${expanded ? "product-row-expanded" : ""}`}>
      <span className={`row-product-icon ${type.toLowerCase()}`}>{type === "Crédito" ? "↗" : type === "Inversión" ? "◒" : "◇"}</span>
      <div className="row-main"><strong>{type}</strong><span>{expanded ? `Solicitud #${product.id} · ${product.months} cuotas` : `Solicitud #${product.id}`}</span></div>
      <strong className="row-amount">{money(product.amount)}</strong>
      <span className={`status-pill ${rejected ? "status-rejected" : signed ? "status-signed" : "status-pending"}`}><i />{rejected ? "No aprobado" : signed ? "Firmado" : product.status}</span>
      {!rejected && !signed && <button className="row-action" type="button" onClick={onSign}>Firmar <span>→</span></button>}
      {signed && <button className="row-action" type="button" onClick={() => onDownload(`/signature/contract/${product.id}`)}>Descargar <span>↓</span></button>}
    </div>
  );
}
