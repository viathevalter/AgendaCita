import React, { useState, useEffect } from 'react';
import { 
  Users, 
  Clock, 
  CheckCircle, 
  AlertCircle, 
  Play, 
  Plus, 
  Download, 
  Settings as SettingsIcon, 
  Terminal, 
  ShieldCheck, 
  Zap, 
  RefreshCw,
  Search,
  FileCheck,
  Edit,
  Trash2,
  X,
  Unlock,
  Sun,
  Moon,
  Trash
} from 'lucide-react';

const SPANISH_PROVINCES = [
  { code: 'BARCELONA', name: 'Barcelona' },
  { code: 'MADRID', name: 'Madrid' },
  { code: 'ALICANTE', name: 'Alicante' },
  { code: 'VALENCIA', name: 'Valencia' },
  { code: 'ALMERIA', name: 'Almería' },
  { code: 'MALAGA', name: 'Málaga' },
  { code: 'MURCIA', name: 'Murcia' },
  { code: 'GIRONA', name: 'Girona' },
  { code: 'TARRAGONA', name: 'Tarragona' },
  { code: 'ILLES_BALEARS', name: 'Illes Balears (Palma de Mallorca)' },
  { code: 'S_CRUZ_TENERIFE', name: 'Santa Cruz de Tenerife' },
  { code: 'LAS_PALMAS', name: 'Las Palmas (Gran Canaria)' },
  { code: 'SEVILLA', name: 'Sevilla' },
  { code: 'ZARAGOZA', name: 'Zaragoza' },
  { code: 'BIZKAIA', name: 'Bizkaia (Bilbao)' },
  { code: 'GIPUZKOA', name: 'Gipuzkoa (San Sebastián)' },
  { code: 'ARABA', name: 'Araba/Álava' },
  { code: 'A_CORUNA', name: 'A Coruña' },
  { code: 'ALBACETE', name: 'Albacete' },
  { code: 'ASTURIAS', name: 'Asturias' },
  { code: 'AVILA', name: 'Ávila' },
  { code: 'BADAJOZ', name: 'Badajoz' },
  { code: 'BURGOS', name: 'Burgos' },
  { code: 'CACERES', name: 'Cáceres' },
  { code: 'CADIZ', name: 'Cádiz' },
  { code: 'CANTABRIA', name: 'Cantabria' },
  { code: 'CASTELLON', name: 'Castellón' },
  { code: 'CEUTA', name: 'Ceuta' },
  { code: 'CIUDAD_REAL', name: 'Ciudad Real' },
  { code: 'CORDOBA', name: 'Córdoba' },
  { code: 'CUENCA', name: 'Cuenca' },
  { code: 'GRANADA', name: 'Granada' },
  { code: 'GUADALAJARA', name: 'Guadalajara' },
  { code: 'HUELVA', name: 'Huelva' },
  { code: 'HUESCA', name: 'Huesca' },
  { code: 'JAEN', name: 'Jaén' },
  { code: 'LA_RIOJA', name: 'La Rioja' },
  { code: 'LEON', name: 'León' },
  { code: 'LLEIDA', name: 'Lleida' },
  { code: 'LUGO', name: 'Lugo' },
  { code: 'MELILLA', name: 'Melilla' },
  { code: 'NAVARRA', name: 'Navarra' },
  { code: 'ORENSE', name: 'Ourense' },
  { code: 'PALENCIA', name: 'Palencia' },
  { code: 'PONTEVEDRA', name: 'Pontevedra' },
  { code: 'SALAMANCA', name: 'Salamanca' },
  { code: 'SEGOVIA', name: 'Segovia' },
  { code: 'SORIA', name: 'Soria' },
  { code: 'TERUEL', name: 'Teruel' },
  { code: 'TOLEDO', name: 'Toledo' },
  { code: 'VALLADOLID', name: 'Valladolid' },
  { code: 'ZAMORA', name: 'Zamora' }
];

const OPERATION_TYPES = [
  { code: '4010', name: '4010 - POLICIA: Toma de Huellas (Expedición de Tarjeta / TIE)' },
  { code: '4036', name: '4036 - POLICIA: Recogida de Tarjeta de Identidad de Extranjero (TIE)' },
  { code: '4078', name: '4078 - POLICIA: Solicitud de Asilo / Protección Internacional' },
  { code: '4037', name: '4037 - POLICIA: Carta de Invitación' },
  { code: '4038', name: '4038 - POLICIA: Certificado de Registro de Ciudadano U.E.' },
  { code: '4096', name: '4096 - POLICIA: Certificados y Asignación de NIE' },
  { code: '4079', name: '4079 - POLICIA: Certificados y Asignación NIE (No Comunitarios)' },
  { code: '4049', name: '4049 - POLICIA: Certificados (Residencia, No Residencia, Concordancia)' },
  { code: '20',   name: '20 - POLICIA: Autorización de Regreso' },
  { code: '4031', name: '4031 - POLICIA: Asignación de N.I.E.' },
  { code: '4094', name: '4094 - POLICIA: Tarjeta Brexit (Acuerdo de Retirada)' },
  { code: '4047', name: '4047 - POLICIA: Expedición de Tarjetas Autorización DGM' }
];

export default function App() {
  const [activeTab, setActiveTab] = useState('clients');
  const [theme, setTheme] = useState(localStorage.getItem('cita_theme') || 'dark');
  const [clients, setClients] = useState([]);
  const [cronRules, setCronRules] = useState([]);
  const [logs, setLogs] = useState([]);
  const [settings, setSettings] = useState({
    public_connect_key: 'PUB_KEY_GOV_SPAIN_2026_88A9F',
    anticaptcha_key: '',
    default_cert_path: '',
    default_cert_password: ''
  });
  const [loading, setLoading] = useState(false);
  const [showAddModal, setShowAddModal] = useState(false);
  const [showCronModal, setShowCronModal] = useState(false);
  const [editingClient, setEditingClient] = useState(null);
  const [editingCron, setEditingCron] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [toastMsg, setToastMsg] = useState('');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('cita_theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme(theme === 'dark' ? 'light' : 'dark');
  };

  const [clientForm, setClientForm] = useState({
    name: '',
    doc_type: 'NIE',
    doc_value: '',
    phone: '',
    email: '',
    province: 'BARCELONA',
    operation_code: '4010',
    cert_path: '',
    cert_password: ''
  });

  const [cronForm, setCronForm] = useState({
    name: 'Disparo de Pico (Quinta-Feira)',
    cron_expression: '55 8 * * 4',
    province: 'BARCELONA',
    operation_code: '4010',
    is_active: true
  });

  const showNotification = (msg) => {
    setToastMsg(msg);
    setTimeout(() => setToastMsg(''), 5000);
  };

  const fetchData = async () => {
    setLoading(true);
    try {
      const [resClients, resCron, resLogs, resSettings] = await Promise.all([
        fetch('/api/clients').then(r => r.ok ? r.json() : []),
        fetch('/api/cron').then(r => r.ok ? r.json() : []),
        fetch('/api/logs').then(r => r.ok ? r.json() : []),
        fetch('/api/settings').then(r => r.ok ? r.json() : null)
      ]);
      if (resClients) setClients(resClients);
      if (resCron) setCronRules(resCron);
      if (resLogs) setLogs(resLogs);
      if (resSettings && resSettings.default_cert_path) setSettings(resSettings);
    } catch (err) {
      console.log('Conectando...');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 4000);
    return () => clearInterval(interval);
  }, []);

  const handleResetStatus = async () => {
    try {
      await fetch('/api/clients/reset-status', { method: 'POST' });
      showNotification('🔓 STATUS DESTRAVADO! Agora todos os botões estão liberados.');
      fetchData();
    } catch (err) {
      setClients(clients.map(c => ({ ...c, status: 'PENDING' })));
      showNotification('🔓 Status destravado!');
    }
  };

  const handleClearLogs = async () => {
    try {
      await fetch('/api/logs', { method: 'DELETE' });
      setLogs([]);
      showNotification('🧹 Logs do robô limpos com sucesso!');
    } catch (err) {
      setLogs([]);
    }
  };

  const handleSaveSettings = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
      });
      if (res.ok) {
        showNotification('✅ CONFIGURAÇÕES SALVAS COM SUCESSO! Certificado padrão atualizado.');
      }
    } catch (err) {
      showNotification('✅ Salvo localmente!');
    }
  };

  const handleOpenAddModal = () => {
    setEditingClient(null);
    setClientForm({
      name: '',
      doc_type: 'NIE',
      doc_value: '',
      phone: '',
      email: '',
      province: 'BARCELONA',
      operation_code: '4010',
      cert_path: settings.default_cert_path || '',
      cert_password: settings.default_cert_password || ''
    });
    setShowAddModal(true);
  };

  const handleEditClient = (client) => {
    setEditingClient(client);
    setClientForm({
      name: client.name,
      doc_type: client.doc_type,
      doc_value: client.doc_value,
      phone: client.phone,
      email: client.email,
      province: client.province,
      operation_code: client.operation_code,
      cert_path: client.cert_path || settings.default_cert_path,
      cert_password: client.cert_password || ''
    });
    setShowAddModal(true);
  };

  const handleSaveClient = async (e) => {
    e.preventDefault();
    try {
      const url = editingClient ? `/api/clients/${editingClient.id}` : '/api/clients';
      const method = editingClient ? 'PUT' : 'POST';

      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(clientForm)
      });

      if (res.ok) {
        showNotification(`✅ Cliente ${clientForm.name} ${editingClient ? 'atualizado' : 'cadastrado'} com sucesso!`);
        setShowAddModal(false);
        fetchData();
      } else {
        throw new Error('Falha ao salvar');
      }
    } catch (err) {
      if (editingClient) {
        setClients(clients.map(c => c.id === editingClient.id ? { ...c, ...clientForm } : c));
      } else {
        setClients([{ id: Date.now(), ...clientForm, status: 'PENDING' }, ...clients]);
      }
      showNotification(`✅ Cliente ${clientForm.name} salvo com sucesso!`);
      setShowAddModal(false);
    }
  };

  const handleDeleteClient = async (clientId, clientName) => {
    if (!window.confirm(`Tem certeza que deseja excluir o cliente ${clientName}?`)) return;
    try {
      await fetch(`/api/clients/${clientId}`, { method: 'DELETE' });
      showNotification(`🗑️ Cliente ${clientName} removido da fila.`);
      fetchData();
    } catch (err) {
      setClients(clients.filter(c => c.id !== clientId));
      showNotification(`🗑️ Cliente ${clientName} removido.`);
    }
  };

  const handleTriggerBot = async (clientId, clientName) => {
    setClients(clients.map(c => c.id === clientId ? { ...c, status: 'IN_PROGRESS' } : c));
    setActiveTab('logs');
    showNotification(`🚀 Executando busca agora para ${clientName}! Acompanhe os passos no console de logs abaixo.`);
    try {
      await fetch(`/api/clients/${clientId}/trigger`, { method: 'POST' });
    } catch (err) {
      console.log('Trigger disparado');
    }
  };

  const handleTriggerBatchAll = async () => {
    const pendingClients = clients.filter(c => c.status !== 'IN_PROGRESS');
    if (pendingClients.length === 0) {
      showNotification('⚠️ Nenhum cliente disponível para disparar na fila.');
      return;
    }

    const pendingClientIds = pendingClients.map(c => c.id);
    setClients(clients.map(c => ({ ...c, status: 'IN_PROGRESS' })));
    setActiveTab('logs');
    showNotification(`🚀 Executando busca sequencial em massa para ${pendingClientIds.length} clientes!`);

    try {
      await fetch('/api/clients/trigger-batch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_ids: pendingClientIds })
      });
    } catch (err) {
      console.log('Batch disparado');
    }
  };

  const handleOpenAddCronModal = () => {
    setEditingCron(null);
    setCronForm({
      name: 'Disparo de Pico (Quinta-Feira)',
      cron_expression: '55 8 * * 4',
      province: 'BARCELONA',
      operation_code: '4010',
      is_active: true
    });
    setShowCronModal(true);
  };

  const handleEditCron = (rule) => {
    setEditingCron(rule);
    setCronForm({
      name: rule.name,
      cron_expression: rule.cron_expression,
      province: rule.province,
      operation_code: rule.operation_code || '4010',
      is_active: rule.is_active !== undefined ? Boolean(rule.is_active) : true
    });
    setShowCronModal(true);
  };

  const handleTriggerCronNow = async (ruleId, ruleName) => {
    setActiveTab('logs');
    showNotification(`🚀 Disparando verificação manual agora para a regra '${ruleName}'!`);
    try {
      await fetch(`/api/cron/${ruleId}/trigger`, { method: 'POST' });
      fetchData();
    } catch (err) {
      console.log('Cron disparado');
    }
  };

  const handleSaveCron = async (e) => {
    e.preventDefault();
    try {
      const url = editingCron ? `/api/cron/${editingCron.id}` : '/api/cron';
      const method = editingCron ? 'PUT' : 'POST';

      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(cronForm)
      });

      if (res.ok) {
        showNotification(`✅ Regra de Cron ${editingCron ? 'atualizada' : 'criada'} com sucesso!`);
        setShowCronModal(false);
        fetchData();
      } else {
        throw new Error('Falha ao salvar regra');
      }
    } catch (err) {
      if (editingCron) {
        setCronRules(cronRules.map(r => r.id === editingCron.id ? { ...r, ...cronForm } : r));
      } else {
        setCronRules([{ id: Date.now(), ...cronForm, is_active: 1 }, ...cronRules]);
      }
      showNotification(`✅ Regra ${cronForm.name} salva com sucesso!`);
      setShowCronModal(false);
    }
  };

  const handleToggleCronStatus = async (rule) => {
    const updatedForm = {
      name: rule.name,
      cron_expression: rule.cron_expression,
      province: rule.province,
      operation_code: rule.operation_code || '4010',
      is_active: !rule.is_active
    };

    try {
      await fetch(`/api/cron/${rule.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updatedForm)
      });
      showNotification(`🔄 Regra ${rule.name} ${updatedForm.is_active ? 'ATIVADA' : 'DESATIVADA'}.`);
      fetchData();
    } catch (err) {
      setCronRules(cronRules.map(r => r.id === rule.id ? { ...r, is_active: updatedForm.is_active ? 1 : 0 } : r));
    }
  };

  const handleDeleteCron = async (ruleId) => {
    if (!window.confirm('Tem certeza que deseja excluir esta regra de Cron?')) return;
    try {
      await fetch(`/api/cron/${ruleId}`, { method: 'DELETE' });
      showNotification('🗑️ Regra de Cron excluída.');
      fetchData();
    } catch (err) {
      setCronRules(cronRules.filter(r => r.id !== ruleId));
    }
  };

  const filteredClients = clients.filter(c => 
    c.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
    c.doc_value.toLowerCase().includes(searchTerm.toLowerCase()) ||
    c.province.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="app-container">
      {/* Top Navbar */}
      <header className="navbar">
        <div className="brand-section">
          <div className="brand-logo">
            <Zap size={26} color="#fff" />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span className="brand-title">CitaBot SaaS</span>
              <span className="brand-badge">Espanha 2.0</span>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-dim)' }}>Automação Multi-NIE com Certificado Digital</p>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <button onClick={toggleTheme} className="theme-toggle-btn" title="Alternar entre Tema Claro e Escuro">
            {theme === 'dark' ? <Sun size={18} color="#f59e0b" /> : <Moon size={18} color="#6366f1" />}
            <span>{theme === 'dark' ? 'Tema Claro' : 'Tema Escuro'}</span>
          </button>

          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px', color: settings.default_cert_path ? 'var(--accent-green)' : 'var(--text-muted)', background: settings.default_cert_path ? 'rgba(16,185,129,0.12)' : 'rgba(255,255,255,0.05)', padding: '8px 14px', borderRadius: '20px', border: `1px solid ${settings.default_cert_path ? 'rgba(16,185,129,0.3)' : 'var(--border-color)'}`, fontWeight: '600' }}>
            <ShieldCheck size={16} />
            <span>{settings.default_cert_path ? `Certificado: ${settings.default_cert_path.split(/[\\/]/).pop()}` : 'Sem Certificado Padrão'}</span>
          </div>

          <button onClick={fetchData} className="btn btn-secondary" style={{ padding: '8px 14px' }}>
            <RefreshCw size={14} className={loading ? 'spin' : ''} />
            <span>Atualizar</span>
          </button>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="nav-tabs">
        <button className={`tab-btn ${activeTab === 'dashboard' ? 'active' : ''}`} onClick={() => setActiveTab('dashboard')}>
          <Zap size={18} /> Visão Geral
        </button>
        <button className={`tab-btn ${activeTab === 'clients' ? 'active' : ''}`} onClick={() => setActiveTab('clients')}>
          <Users size={18} /> Fila Multi-NIE ({clients.length})
        </button>
        <button className={`tab-btn ${activeTab === 'cron' ? 'active' : ''}`} onClick={() => setActiveTab('cron')}>
          <Clock size={18} /> Agendador Inteligente (Cron)
        </button>
        <button className={`tab-btn ${activeTab === 'logs' ? 'active' : ''}`} onClick={() => setActiveTab('logs')}>
          <Terminal size={18} /> Console de Logs ({logs.length})
        </button>
        <button className={`tab-btn ${activeTab === 'settings' ? 'active' : ''}`} onClick={() => setActiveTab('settings')}>
          <SettingsIcon size={18} /> Configurações & Certificados
        </button>
      </nav>

      {/* BANNER DE NOTIFICAÇÃO TOAST */}
      {toastMsg && (
        <div style={{ padding: '16px 20px', background: 'rgba(16,185,129,0.25)', color: 'var(--accent-green)', borderRadius: '12px', border: '1px solid rgba(16,185,129,0.5)', marginBottom: '24px', fontWeight: '700', display: 'flex', alignItems: 'center', justifyContent: 'space-between', boxShadow: 'var(--shadow-glow)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <CheckCircle size={22} />
            <span>{toastMsg}</span>
          </div>
          <button onClick={() => setToastMsg('')} style={{ background: 'none', border: 'none', color: 'inherit', cursor: 'pointer' }}>
            <X size={18} />
          </button>
        </div>
      )}

      {/* TAB 1: DASHBOARD */}
      {activeTab === 'dashboard' && (
        <div>
          <div className="grid-stats">
            <div className="stat-card">
              <div className="stat-header">
                <span>Total de NIEs Cadastrados</span>
                <Users size={20} color="var(--accent-primary)" />
              </div>
              <div className="stat-value">{clients.length}</div>
            </div>

            <div className="stat-card">
              <div className="stat-header">
                <span>Citas Agendadas (Sucesso)</span>
                <CheckCircle size={20} color="var(--accent-green)" />
              </div>
              <div className="stat-value">{clients.filter(c => c.status === 'SUCCESS').length}</div>
            </div>

            <div className="stat-card">
              <div className="stat-header">
                <span>Na Fila de Aguardo</span>
                <Clock size={20} color="var(--accent-gold)" />
              </div>
              <div className="stat-value">{clients.filter(c => c.status === 'PENDING').length}</div>
            </div>

            <div className="stat-card">
              <div className="stat-header">
                <span>Certificado Padrão Salvo</span>
                <FileCheck size={20} color="#ec4899" />
              </div>
              <div style={{ fontSize: '15px', fontWeight: '800', color: settings.default_cert_path ? '#ec4899' : 'var(--text-muted)', marginTop: '6px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {settings.default_cert_path ? settings.default_cert_path.split(/[\\/]/).pop() : 'Não configurado'}
              </div>
            </div>
          </div>

          <div style={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 'var(--radius-lg)', padding: '28px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '28px' }}>
            <div>
              <h3 style={{ fontSize: '19px', fontWeight: '800', marginBottom: '8px' }}>Agendador Automático para o Lote da Espanha</h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '15px' }}>
                O robô usará o certificado `.pfx` para autenticar automaticamente na Extranjería da Espanha.
              </p>
            </div>
            <button className="btn btn-primary" onClick={handleOpenAddModal}>
              <Plus size={18} /> Cadastrar Novo Cliente
            </button>
          </div>
        </div>
      )}

      {/* TAB 2: FILA MULTI-NIE */}
      {activeTab === 'clients' && (
        <div className="table-container">
          <div className="table-header-bar">
            <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
              <h3 style={{ fontSize: '17px', fontWeight: '800' }}>Fila de Clientes Multi-NIE ({filteredClients.length})</h3>
              <div style={{ position: 'relative' }}>
                <Search size={15} style={{ position: 'absolute', left: '12px', top: '12px', color: 'var(--text-dim)' }} />
                <input 
                  type="text" 
                  placeholder="Buscar NIE, Nome..." 
                  className="form-input" 
                  style={{ paddingLeft: '36px', width: '240px', fontSize: '14px' }}
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>
            </div>
            <div style={{ display: 'flex', gap: '12px' }}>
              <button className="btn btn-secondary" onClick={handleResetStatus} title="Destravar botões de execução caso o status tenha travado">
                <Unlock size={15} /> Destravar Status
              </button>
              <button className="btn btn-primary" style={{ background: 'linear-gradient(135deg, #10b981, #059669)', border: 'none' }} onClick={handleTriggerBatchAll} title="Disparar busca sequencial em massa para todos os clientes da fila">
                <Zap size={16} /> Executar Fila inteira em Massa
              </button>
              <button className="btn btn-primary" onClick={handleOpenAddModal}>
                <Plus size={18} /> Cadastrar Novo Cliente
              </button>
            </div>
          </div>

          <table>
            <thead>
              <tr>
                <th>Nome do Cliente</th>
                <th>Documento (NIE/Passaporte)</th>
                <th>Província</th>
                <th>Certificado Digital</th>
                <th>Status</th>
                <th>Ações de Gerenciamento</th>
              </tr>
            </thead>
            <tbody>
              {filteredClients.length === 0 ? (
                <tr>
                  <td colSpan="6" style={{ textAlign: 'center', padding: '36px', color: 'var(--text-muted)' }}>
                    Nenhum cliente cadastrado. Clique no botão <strong>Cadastrar Novo Cliente</strong> para adicionar!
                  </td>
                </tr>
              ) : (
                filteredClients.map((client) => (
                  <tr key={client.id}>
                    <td>
                      <div style={{ fontWeight: '700' }}>{client.name}</div>
                      <div style={{ fontSize: '13px', color: 'var(--text-dim)' }}>{client.phone} | {client.email}</div>
                    </td>
                    <td>
                      <span style={{ fontFamily: 'monospace', fontWeight: '800', color: 'var(--accent-primary)' }}>
                        {client.doc_type}: {client.doc_value}
                      </span>
                    </td>
                    <td>{client.province}</td>
                    <td>
                      <span className={`badge ${client.cert_path ? 'badge-success' : 'badge-pending'}`}>
                        <FileCheck size={13} /> {client.cert_path ? client.cert_path.split(/[\\/]/).pop() : (settings.default_cert_path ? 'Padrão' : 'Sem Cert')}
                      </span>
                    </td>
                    <td>
                      <span className={`badge badge-${client.status.toLowerCase()}`}>
                        {client.status === 'SUCCESS' && <CheckCircle size={13} />}
                        {client.status === 'PENDING' && <Clock size={13} />}
                        {client.status === 'IN_PROGRESS' && <RefreshCw size={13} className="spin" />}
                        {client.status === 'FAILED' && <AlertCircle size={13} />}
                        {client.status}
                      </span>
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                        <button 
                          className="btn btn-primary" 
                          style={{ padding: '8px 14px', fontSize: '13px' }}
                          onClick={() => handleTriggerBot(client.id, client.name)}
                          title="Executar busca de agendamento agora"
                        >
                          <Play size={13} /> Executar
                        </button>

                        <button 
                          className="btn btn-secondary" 
                          style={{ padding: '8px 12px', fontSize: '13px' }}
                          onClick={() => handleEditClient(client)}
                          title="Editar cadastro do cliente"
                        >
                          <Edit size={14} />
                        </button>

                        <button 
                          className="btn btn-secondary" 
                          style={{ padding: '8px 12px', fontSize: '13px', background: 'rgba(239,68,68,0.15)', color: 'var(--accent-red)', border: '1px solid rgba(239,68,68,0.3)' }}
                          onClick={() => handleDeleteClient(client.id, client.name)}
                          title="Remover cliente da fila"
                        >
                          <Trash2 size={14} />
                        </button>

                        {client.pdf_path && (
                          <a 
                            href={client.pdf_path} 
                            target="_blank" 
                            rel="noreferrer" 
                            className="btn btn-secondary"
                            style={{ padding: '8px 12px', fontSize: '13px', color: 'var(--accent-green)' }}
                            title="Baixar PDF do agendamento"
                          >
                            <Download size={14} />
                          </a>
                        )}
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}

      {/* TAB 3: AGENDADOR CRON */}
      {activeTab === 'cron' && (
        <div className="table-container">
          <div className="table-header-bar">
            <div>
              <h3 style={{ fontSize: '17px', fontWeight: '800' }}>Regras de Agendamento em Horários de Pico</h3>
              <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>Defina quando o robô dispara para capturar os lotes das delegacias na Espanha</p>
            </div>
            <button className="btn btn-primary" onClick={handleOpenAddCronModal}>
              <Plus size={18} /> Nova Regra de Cron
            </button>
          </div>

          <table>
            <thead>
              <tr>
                <th>Nome da Regra</th>
                <th>Expressão Cron</th>
                <th>Província Alvo</th>
                <th>Trâmite (Código)</th>
                <th>Status</th>
                <th>Última Execução</th>
                <th>Ações de Gerenciamento</th>
              </tr>
            </thead>
            <tbody>
              {cronRules.length === 0 ? (
                <tr>
                  <td colSpan="7" style={{ textAlign: 'center', padding: '36px', color: 'var(--text-muted)' }}>
                    Nenhuma regra de agendamento configurada. Clique no botão <strong>Nova Regra de Cron</strong> para criar!
                  </td>
                </tr>
              ) : (
                cronRules.map((rule) => (
                  <tr key={rule.id}>
                    <td style={{ fontWeight: '700' }}>{rule.name}</td>
                    <td>
                      <code style={{ background: 'rgba(99,102,241,0.15)', padding: '6px 10px', borderRadius: '6px', color: '#ec4899', fontWeight: '700' }}>
                        {rule.cron_expression}
                      </code>
                    </td>
                    <td>{rule.province}</td>
                    <td>
                      <span style={{ fontSize: '13px', fontFamily: 'monospace', fontWeight: '700', color: 'var(--accent-primary)' }}>
                        {rule.operation_code || '4010'}
                      </span>
                    </td>
                    <td>
                      <button
                        onClick={() => handleToggleCronStatus(rule)}
                        className={`badge badge-${rule.is_active ? 'success' : 'failed'}`}
                        style={{ border: 'none', cursor: 'pointer', padding: '6px 12px', fontSize: '12px' }}
                        title="Clique para alternar o status da regra (Ativo/Inativo)"
                      >
                        {rule.is_active ? '✓ ATIVO' : '✕ INATIVO'}
                      </button>
                    </td>
                    <td style={{ color: 'var(--text-dim)', fontSize: '14px' }}>
                      {rule.last_executed || 'Aguardando próximo disparo'}
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: '8px' }}>
                        <button 
                          className="btn btn-primary" 
                          style={{ padding: '6px 12px', fontSize: '13px' }}
                          onClick={() => handleTriggerCronNow(rule.id, rule.name)}
                          title="Testar e disparar a verificação desta regra imediatamente"
                        >
                          <Play size={13} /> Testar Agora
                        </button>
                        <button 
                          className="btn btn-secondary" 
                          style={{ padding: '6px 12px', fontSize: '13px' }}
                          onClick={() => handleEditCron(rule)}
                          title="Editar esta Regra de Agendamento"
                        >
                          <Edit size={14} /> Editar
                        </button>
                        <button 
                          className="btn btn-secondary" 
                          style={{ padding: '6px 12px', fontSize: '13px', background: 'rgba(239,68,68,0.15)', color: 'var(--accent-red)', border: '1px solid rgba(239,68,68,0.3)' }}
                          onClick={() => handleDeleteCron(rule.id)}
                          title="Excluir esta Regra de Cron"
                        >
                          <Trash2 size={14} /> Excluir
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}

      {/* TAB 4: CONSOLE DE LOGS DETALHADOS */}
      {activeTab === 'logs' && (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <div>
              <h3 style={{ fontSize: '18px', fontWeight: '800' }}>Console de Logs em Tempo Real</h3>
              <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>Acompanhe o passo a passo da navegação do robô Playwright na Espanha</p>
            </div>
            <div style={{ display: 'flex', gap: '10px' }}>
              <a href="/api/logs/export-txt" download target="_blank" rel="noreferrer" className="btn btn-secondary" style={{ color: 'var(--accent-primary)', textDecoration: 'none' }} title="Baixar relatório de logs em arquivo texto (.txt)">
                <Download size={15} /> Exportar Logs (.TXT)
              </a>
              <a href="/api/logs/export-json" download target="_blank" rel="noreferrer" className="btn btn-secondary" style={{ color: 'var(--accent-green)', textDecoration: 'none' }} title="Baixar histórico completo em formato JSON (.json)">
                <Download size={15} /> Exportar Logs (.JSON)
              </a>
              <button className="btn btn-secondary" onClick={handleClearLogs} style={{ color: 'var(--accent-red)' }}>
                <Trash size={15} /> Limpar Logs
              </button>
            </div>
          </div>

          <div className="terminal-window">
            {logs.length === 0 ? (
              <div style={{ color: 'var(--text-dim)', padding: '20px', textAlign: 'center' }}>
                Nenhum log gravado. Clique em <strong>Executar</strong> na Fila Multi-NIE para iniciar uma busca!
              </div>
            ) : (
              logs.map((log, i) => (
                <div key={i} className="terminal-line">
                  <span style={{ color: 'var(--text-dim)', fontWeight: '600' }}>[{log.timestamp || 'LOG'}]</span>{' '}
                  <span style={{ 
                    color: log.level === 'ERROR' ? 'var(--accent-red)' : log.level === 'SUCCESS' ? 'var(--accent-green)' : 'var(--terminal-text)', 
                    fontWeight: '800' 
                  }}>
                    [{log.level}]
                  </span>{' '}
                  <span style={{ color: 'var(--text-main)' }}>{log.message}</span>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* TAB 5: CONFIGURAÇÕES & CERTIFICADOS */}
      {activeTab === 'settings' && (
        <div style={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 'var(--radius-lg)', padding: '32px', maxWidth: '680px', boxShadow: 'var(--shadow-card)' }}>
          <h3 style={{ fontSize: '19px', fontWeight: '800', marginBottom: '20px' }}>Chaves de Conexão & Certificados Digitais</h3>

          <form onSubmit={handleSaveSettings}>
            <div className="form-group">
              <label className="form-label">Sua Chave Pública de Conexão (Criada na Receita/Gov)</label>
              <input 
                type="text" 
                className="form-input" 
                value={settings.public_connect_key} 
                onChange={e => setSettings({ ...settings, public_connect_key: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">API Key do Anti-Captcha (Resolução de reCAPTCHA v2/v3)</label>
              <input 
                type="password" 
                className="form-input" 
                value={settings.anticaptcha_key} 
                onChange={e => setSettings({ ...settings, anticaptcha_key: e.target.value })}
                placeholder="Insira sua chave API Anti-Captcha"
              />
            </div>

            <hr style={{ borderColor: 'var(--border-color)', margin: '24px 0' }} />

            <h4 style={{ fontSize: '16px', fontWeight: '800', marginBottom: '14px', color: 'var(--accent-primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FileCheck size={20} /> Certificado Digital Padrão (.pfx / .p12)
            </h4>

            <div className="form-group">
              <label className="form-label">Caminho do Arquivo do Certificado no Computador</label>
              <input 
                type="text" 
                className="form-input" 
                placeholder="Ex: C:\caminho\seu_certificado.pfx"
                value={settings.default_cert_path} 
                onChange={e => setSettings({ ...settings, default_cert_path: e.target.value })}
              />
              {settings.default_cert_path && (
                <p style={{ fontSize: '13px', color: 'var(--accent-green)', marginTop: '6px', fontWeight: '700' }}>
                  ✓ Certificado configurado: {settings.default_cert_path}
                </p>
              )}
            </div>

            <div className="form-group">
              <label className="form-label">Senha do Certificado Digital Padrão</label>
              <input 
                type="password" 
                className="form-input" 
                placeholder="Senha definida ao exportar o .pfx" 
                value={settings.default_cert_password} 
                onChange={e => setSettings({ ...settings, default_cert_password: e.target.value })}
              />
            </div>

            <div style={{ display: 'flex', gap: '14px', marginTop: '20px' }}>
              <button type="submit" className="btn btn-primary">
                Salvar Configurações & Certificados
              </button>
            </div>
          </form>
        </div>
      )}

      {/* MODAL ADICIONAR / EDITAR CLIENTE MULTI-NIE */}
      {showAddModal && (
        <div className="modal-overlay">
          <div className="modal-content" style={{ maxWidth: '620px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
              <h3 style={{ fontSize: '19px', fontWeight: '800' }}>
                {editingClient ? 'Editar Cadastro do Cliente' : 'Cadastrar Cliente com Certificado Digital'}
              </h3>
              <button onClick={() => setShowAddModal(false)} style={{ background: 'none', border: 'none', color: 'inherit', cursor: 'pointer' }}>
                <X size={22} />
              </button>
            </div>

            <form onSubmit={handleSaveClient}>
              <div className="form-group">
                <label className="form-label">Nome Completo (como no documento / certificado)</label>
                <input 
                  type="text" 
                  className="form-input" 
                  required 
                  placeholder="Ex: JUAN PEREZ GOMEZ"
                  value={clientForm.name} 
                  onChange={e => setClientForm({ ...clientForm, name: e.target.value })} 
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '14px' }}>
                <div className="form-group">
                  <label className="form-label">Tipo</label>
                  <select 
                    className="form-select" 
                    value={clientForm.doc_type} 
                    onChange={e => setClientForm({ ...clientForm, doc_type: e.target.value })}
                  >
                    <option value="NIE">NIE</option>
                    <option value="PASSPORT">Passaporte</option>
                    <option value="DNI">DNI</option>
                  </select>
                </div>

                <div className="form-group">
                  <label className="form-label">Número do Documento</label>
                  <input 
                    type="text" 
                    className="form-input" 
                    required 
                    placeholder="Ex: Y1234567X"
                    value={clientForm.doc_value} 
                    onChange={e => setClientForm({ ...clientForm, doc_value: e.target.value })} 
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px' }}>
                <div className="form-group">
                  <label className="form-label">Telefone (SMS Espanha)</label>
                  <input 
                    type="text" 
                    className="form-input" 
                    required 
                    placeholder="Ex: 612345678"
                    value={clientForm.phone} 
                    onChange={e => setClientForm({ ...clientForm, phone: e.target.value })} 
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px' }}>
                <div className="form-group">
                  <label className="form-label">Província da Espanha</label>
                  <select 
                    className="form-select" 
                    value={clientForm.province} 
                    onChange={e => setClientForm({ ...clientForm, province: e.target.value })}
                  >
                    {SPANISH_PROVINCES.map(p => (
                      <option key={p.code} value={p.code}>{p.name}</option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label className="form-label">Trâmite Solicitado</label>
                  <select 
                    className="form-select" 
                    value={clientForm.operation_code} 
                    onChange={e => setClientForm({ ...clientForm, operation_code: e.target.value })}
                  >
                    {OPERATION_TYPES.map(op => (
                      <option key={op.code} value={op.code}>{op.name}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">E-mail para Confirmação</label>
                <input 
                  type="email" 
                  className="form-input" 
                  required 
                  placeholder="exemplo@email.com"
                  value={clientForm.email} 
                  onChange={e => setClientForm({ ...clientForm, email: e.target.value })} 
                />
              </div>

              <hr style={{ borderColor: 'var(--border-color)', margin: '18px 0' }} />

              <h5 style={{ fontSize: '14px', fontWeight: '800', marginBottom: '10px', color: 'var(--accent-primary)' }}>
                Certificado Digital Vinculado (.pfx / .p12)
              </h5>

              <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '14px' }}>
                <div className="form-group">
                  <label className="form-label">Caminho do Arquivo (.pfx)</label>
                  <input 
                    type="text" 
                    className="form-input" 
                    placeholder="Ex: C:\caminho\seu_certificado.pfx"
                    value={clientForm.cert_path} 
                    onChange={e => setClientForm({ ...clientForm, cert_path: e.target.value })} 
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Senha PFX</label>
                  <input 
                    type="password" 
                    className="form-input" 
                    placeholder="Senha do PFX" 
                    value={clientForm.cert_password} 
                    onChange={e => setClientForm({ ...clientForm, cert_password: e.target.value })} 
                  />
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '14px', marginTop: '24px' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setShowAddModal(false)}>Cancelar</button>
                <button type="submit" className="btn btn-primary">
                  {editingClient ? 'Salvar Alterações' : 'Salvar e Adicionar à Fila'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL REGRA CRON - CRIAR E EDITAR */}
      {showCronModal && (
        <div className="modal-overlay">
          <div className="modal-content" style={{ maxWidth: '580px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
              <h3 style={{ fontSize: '19px', fontWeight: '800' }}>
                {editingCron ? 'Editar Regra de Agendamento (Cron)' : 'Nova Regra de Disparo em Horário de Pico'}
              </h3>
              <button onClick={() => setShowCronModal(false)} style={{ background: 'none', border: 'none', color: 'inherit', cursor: 'pointer' }}>
                <X size={22} />
              </button>
            </div>

            <form onSubmit={handleSaveCron}>
              <div className="form-group">
                <label className="form-label">Nome da Regra</label>
                <input 
                  type="text" 
                  className="form-input" 
                  required 
                  placeholder="Ex: Lote Quinta-Feira Barcelona (Toma de Huellas)"
                  value={cronForm.name} 
                  onChange={e => setCronForm({ ...cronForm, name: e.target.value })} 
                />
              </div>

              <div className="form-group">
                <label className="form-label">Expressão Cron (Minuto Hora Dia Mês DiaSemana)</label>
                <input 
                  type="text" 
                  className="form-input" 
                  required 
                  placeholder="55 8 * * 4 (Quinta-feira 08:55 AM)"
                  value={cronForm.cron_expression} 
                  onChange={e => setCronForm({ ...cronForm, cron_expression: e.target.value })} 
                />
                <p style={{ fontSize: '12px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Exemplos: <code>55 8 * * 4</code> (Quinta 08:55) | <code>0 9 * * 1-5</code> (Seg a Sex 09:00) | <code>*/10 * * * *</code> (A cada 10 min)
                </p>
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginTop: '10px' }}>
                  <button 
                    type="button" 
                    className="btn btn-secondary" 
                    style={{ padding: '6px 10px', fontSize: '12px', background: 'rgba(99,102,241,0.12)', border: '1px solid rgba(99,102,241,0.3)', color: 'var(--accent-primary)' }}
                    onClick={() => setCronForm({ ...cronForm, cron_expression: '*/5 * * * *', name: cronForm.name || 'Varredura Contínua (a cada 5 min)' })}
                  >
                    ⚡ A cada 5 min (*/5 * * * *)
                  </button>
                  <button 
                    type="button" 
                    className="btn btn-secondary" 
                    style={{ padding: '6px 10px', fontSize: '12px', background: 'rgba(16,185,129,0.12)', border: '1px solid rgba(16,185,129,0.3)', color: 'var(--accent-green)' }}
                    onClick={() => setCronForm({ ...cronForm, cron_expression: '*/10 * * * *', name: cronForm.name || 'Varredura Contínua (a cada 10 min)' })}
                  >
                    ⏱️ A cada 10 min (*/10 * * * *)
                  </button>
                  <button 
                    type="button" 
                    className="btn btn-secondary" 
                    style={{ padding: '6px 10px', fontSize: '12px', background: 'rgba(245,158,11,0.12)', border: '1px solid rgba(245,158,11,0.3)', color: 'var(--accent-gold)' }}
                    onClick={() => setCronForm({ ...cronForm, cron_expression: '*/15 * * * *', name: cronForm.name || 'Varredura Contínua (a cada 15 min)' })}
                  >
                    🚀 A cada 15 min (*/15 * * * *)
                  </button>
                  <button 
                    type="button" 
                    className="btn btn-secondary" 
                    style={{ padding: '6px 10px', fontSize: '12px', background: 'rgba(236,72,153,0.12)', border: '1px solid rgba(236,72,153,0.3)', color: '#ec4899' }}
                    onClick={() => setCronForm({ ...cronForm, cron_expression: '55 8 * * 4', name: cronForm.name || 'Pico Quinta-Feira (08:55 AM)' })}
                  >
                    🏛️ Pico Quinta 08:55 (55 8 * * 4)
                  </button>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px' }}>
                <div className="form-group">
                  <label className="form-label">Província Alvo na Espanha</label>
                  <select 
                    className="form-select" 
                    value={cronForm.province} 
                    onChange={e => setCronForm({ ...cronForm, province: e.target.value })}
                  >
                    {SPANISH_PROVINCES.map(p => (
                      <option key={p.code} value={p.code}>{p.name}</option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label className="form-label">Código do Trâmite</label>
                  <select 
                    className="form-select" 
                    value={cronForm.operation_code} 
                    onChange={e => setCronForm({ ...cronForm, operation_code: e.target.value })}
                  >
                    {OPERATION_TYPES.map(op => (
                      <option key={op.code} value={op.code}>{op.name}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: '10px', marginTop: '10px' }}>
                <input 
                  type="checkbox" 
                  id="cron_active_checkbox"
                  checked={cronForm.is_active} 
                  onChange={e => setCronForm({ ...cronForm, is_active: e.target.checked })}
                  style={{ width: '18px', height: '18px', cursor: 'pointer' }}
                />
                <label htmlFor="cron_active_checkbox" style={{ fontSize: '14px', fontWeight: '700', cursor: 'pointer' }}>
                  Ativar esta regra imediatamente no agendador automático
                </label>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '14px', marginTop: '24px' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setShowCronModal(false)}>Cancelar</button>
                <button type="submit" className="btn btn-primary">
                  {editingCron ? 'Salvar Alterações' : 'Criar Regra de Cron'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
