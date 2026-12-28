PRAGMA foreign_keys = ON;

-- 1. UTILIZADORES DO SISTEMA
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (
        role IN ('ADMIN', 'OPERATOR')
    ),
    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. CLIENTES
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_code TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    phone TEXT,
    neighborhood TEXT NOT NULL,
    street TEXT,
    house_number TEXT NOT NULL,
    address_reference TEXT,
    status TEXT NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'INACTIVE', 'SUSPENDED')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 3. CONTADORES
CREATE TABLE IF NOT EXISTS meters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meter_number TEXT NOT NULL UNIQUE,
    client_id INTEGER NOT NULL,
    installation_date TEXT NOT NULL,
    removal_date TEXT,
    status TEXT NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'REMOVED', 'DAMAGED')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

-- 4. LEITURAS DOS CONTADORES
CREATE TABLE IF NOT EXISTS readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meter_id INTEGER NOT NULL,
    reference_month INTEGER NOT NULL
        CHECK (reference_month BETWEEN 1 AND 12),
    reference_year INTEGER NOT NULL
        CHECK (reference_year >= 2000),
    previous_reading REAL NOT NULL
        CHECK (previous_reading >= 0),
    current_reading REAL NOT NULL
        CHECK (current_reading >= previous_reading),
    consumption REAL NOT NULL
        CHECK (consumption >= 0),
    reading_date TEXT NOT NULL,
    registered_by INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (meter_id, reference_month, reference_year),

    FOREIGN KEY (meter_id) REFERENCES meters(id),
    FOREIGN KEY (registered_by) REFERENCES users(id)
);

-- 5. FACTURAS
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT NOT NULL UNIQUE,
    client_id INTEGER NOT NULL,
    reading_id INTEGER NOT NULL UNIQUE,

    reference_month INTEGER NOT NULL
        CHECK (reference_month BETWEEN 1 AND 12),
    reference_year INTEGER NOT NULL
        CHECK (reference_year >= 2000),

    consumption REAL NOT NULL CHECK (consumption >= 0),

    base_amount_cents INTEGER NOT NULL
        CHECK (base_amount_cents >= 0),

    late_fee_cents INTEGER NOT NULL DEFAULT 0
        CHECK (late_fee_cents >= 0),

    total_amount_cents INTEGER NOT NULL
        CHECK (total_amount_cents >= 0),

    issue_date TEXT NOT NULL,
    due_date TEXT NOT NULL,

    late_fee_applied_at TEXT,

    status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'PARTIAL', 'PAID', 'CANCELLED')),

    created_by INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (client_id, reference_month, reference_year),

    FOREIGN KEY (client_id) REFERENCES clients(id),
    FOREIGN KEY (reading_id) REFERENCES readings(id),
    FOREIGN KEY (created_by) REFERENCES users(id),

    CHECK (
        total_amount_cents = base_amount_cents + late_fee_cents
    )
);

-- 6. PAGAMENTOS
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    receipt_number TEXT NOT NULL UNIQUE,
    invoice_id INTEGER NOT NULL,

    amount_cents INTEGER NOT NULL
        CHECK (amount_cents > 0),

    payment_method TEXT NOT NULL
        CHECK (
            payment_method IN (
                'CASH',
                'MPESA',
                'EMOLA',
                'BANK',
                'OTHER'
            )
        ),

    payment_date TEXT NOT NULL,
    received_by INTEGER NOT NULL,

    status TEXT NOT NULL DEFAULT 'CONFIRMED'
        CHECK (status IN ('CONFIRMED', 'REVERSED')),

    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (invoice_id) REFERENCES invoices(id),
    FOREIGN KEY (received_by) REFERENCES users(id)
);

-- 7. HISTORICO DE OPERACOES
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    entity TEXT NOT NULL,
    entity_id INTEGER,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 8. CONFIGURACOES DO SISTEMA
CREATE TABLE IF NOT EXISTS settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL,
    description TEXT
);

-- TARIFAS INICIAIS
INSERT OR IGNORE INTO settings
(setting_key, setting_value, description)
VALUES
('minimum_consumption', '1', 'Consumo minimo faturavel em m3'),
('maximum_fixed_consumption', '5', 'Limite da tarifa fixa em m3'),
('fixed_price_cents', '37500', 'Tarifa fixa de 375 MT'),
('price_per_m3_cents', '7500', 'Preco de 75 MT por m3 acima de 5'),
('late_fee_percentage', '15', 'Multa percentual por atraso'),
('payment_deadline_day', '10', 'Ultimo dia para pagamento sem multa'),
('currency', 'MZN', 'Moeda do sistema');

-- 9. INDICES PARA PESQUISAS RAPIDAS
CREATE INDEX IF NOT EXISTS idx_clients_name
ON clients(full_name);

CREATE INDEX IF NOT EXISTS idx_clients_code
ON clients(client_code);

CREATE INDEX IF NOT EXISTS idx_invoices_client
ON invoices(client_id);

CREATE INDEX IF NOT EXISTS idx_invoices_status
ON invoices(status);

CREATE INDEX IF NOT EXISTS idx_payments_invoice
ON payments(invoice_id);

CREATE INDEX IF NOT EXISTS idx_readings_meter
ON readings(meter_id);
