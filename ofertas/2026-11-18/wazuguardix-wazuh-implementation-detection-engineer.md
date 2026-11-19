---
tipo: oferta
id: 2026-11-18--wazuguardix-wazuh-implementation-detection-engineer
legacy_id: null
empresa: WazuGuardix
cargo: Wazuh Implementation & Detection Engineer (SOC / SIEM)
url: https://wazuguardix.com/
portal: WazuGuardix Careers / Workable
fecha_captura: '2026-11-18'
modalidad: 100% Remoto (Async / Global & LatAm)
idioma: Inglés (C1)
salario: $2,800 - $4,200 USD/mes
match_score: 94
prioridad: descartada
estado: descartada
angulo: secops-siem
cv: cvs-generados/2026-11-19/cv-felipe-vergara-wazuguardix-wazuh-implementation-detection-engineer.md
motivo_descarte: Descartada por el usuario en revisión de postulación
keywords:
- Wazuh SIEM
- OpenSearch
- Docker
- Linux Administration
- Custom Wazuh Rules & Decoders
- Python
- Ticketing & Incident Integration
- MITRE ATT&CK
- SOC L1/L2
brechas:
- Reglas Sigma y Suricata IDS deseables para el rol de Detection Engineer
- Microsoft Sentinel (KQL) opcional en clientes híbridos
notas: MSSP 100% remoto y asíncrono especializado en Wazuh. No exige 5+ años de DevOps y ofrece tiempo de estudio pagado y patrocinio de certificaciones.
fecha_postulacion: null
actualizado: '2026-11-19'
---

# WazuGuardix — Wazuh Implementation & Detection Engineer (SOC / SIEM)

- **Fecha de captura:** 2026-11-18
- **URL de la oferta:** [Link directo](https://wazuguardix.com/)
- **Portal de origen:** WazuGuardix Careers / Workable
- **Modalidad y Ubicación:** 100% Remoto (Async — Latinoamérica / Global)
- **Idioma requerido:** Inglés (C1)
- **Rango salarial estimado:** $2,800 - $4,200 USD/mes
- **Match Score:** **94/100** (🔥 Prioridad Alta)

## Desglose del Match Score
- Alineación Técnica (35/35): Calce exacto con el stack real que Felipe opera en producción en Colektia: despliegue, escalamiento y hardening de clústeres Wazuh, administración de Linux, OpenSearch, Docker, integración con sistemas de incidentes y creación de reglas personalizadas de detección + scripting en Python.
- Modalidad Remota (20/20): 100% remoto y asíncrono orientado a resultados.
- Inglés C1 (15/15): Reportes de incidentes y comunicación técnica directa con clientes internacionales en inglés.
- Salario / Empresa (11/15): MSSP boutique especializado en Wazuh con patrocinio de certificaciones y horario de estudio pagado.
- Factibilidad / Brecha (13/15): Calce real de seniority (2+ años operando Wazuh y SecOps en Colektia + 2 años de seguridad/fraude en Trollbox). Brecha menor en Suricata/Sigma.

## Requisitos Clave y Keywords ATS de la Oferta
- Wazuh SIEM/XDR deployment, scaling & cluster hardening.
- Linux server administration, OpenSearch & Docker containerization.
- Custom Wazuh Rules & Decoders, alert tuning, false-positive reduction.
- Python scripting & integration with ticketing/incident response platforms.
- MITRE ATT&CK framework & incident investigation.

## Puntos Fuertes de Felipe para esta Vacante (Qué destacar en el CV)
- Upgrade integral a Wazuh 4.14.10 (Manager, Indexer, Dashboard y ~100 agentes) en infraestructura Docker sobre Linux (Linode).
- Erradicación de incidente crítico de criptominería (*devil-miner*) persistido en `ossec.conf`, hardening con UFW y monitoreo FIM en tiempo real sobre `/wazuh_etc`.
- Desarrollo de reglas personalizadas de detección en Wazuh (IDs `100100–100350`) y reducción de saturación de disco de ~111 GB a ~30% con pre-filtrado `rsyslog`, `logrotate` y políticas ISM de OpenSearch (30d hot / 365d closed).
- Integración automatizada de alertas e incidentes con `incident.io`, Slack y Airtable vía Webhooks y APIs REST.

## Brechas o Puntos a Preparar para la Entrevista
- Repasar la sintaxis de reglas Sigma y cómo se traducen a reglas XML de Wazuh.
- Preparar el caso paso a paso de cómo diagnosticó y limpió la saturación de OpenSearch y el malware en `ossec.conf`.
