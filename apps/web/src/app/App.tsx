import { useQuery } from "@tanstack/react-query";
import {
  Alert,
  Card,
  Descriptions,
  Flex,
  Layout,
  Space,
  Tag,
  Typography,
} from "antd";
import { Link, Route, Routes } from "react-router-dom";

import { readinessQueryOptions } from "../api/health";

const { Header, Content, Footer } = Layout;
const { Paragraph, Text, Title } = Typography;

function HomePage() {
  const readiness = useQuery(readinessQueryOptions);
  const ready = readiness.data?.status === "ready";

  return (
    <Space orientation="vertical" size="large" className="page-stack">
      <section className="hero">
        <Text className="eyebrow">SCHORDER / M0</Text>
        <Title level={1}>校园点餐，从可信底座开始。</Title>
        <Paragraph className="hero-copy">
          当前页面是工程底座验证界面。它确认前端应用壳、路由、查询层和后端健康检查已经接通；
          登录、商店和订单功能会从后续里程碑开始逐步出现。
        </Paragraph>
      </section>

      <div className="status-grid">
        <Card title="API 就绪状态" className="status-card">
          <Flex align="center" justify="space-between" gap="middle" wrap>
            <Space>
              <Tag color={ready ? "success" : readiness.isPending ? "processing" : "error"}>
                {ready ? "READY" : readiness.isPending ? "CHECKING" : "UNAVAILABLE"}
              </Tag>
              <Text type="secondary">
                {ready ? "数据库与 Redis 均可用" : "等待依赖或后端启动"}
              </Text>
            </Space>
            <Text code>/health/ready</Text>
          </Flex>
          {readiness.isError ? (
            <Alert
              className="status-alert"
              type="warning"
              showIcon
              title="暂时无法读取后端就绪状态"
              description="请确认 FastAPI、PostgreSQL 和 Redis 已启动。"
            />
          ) : null}
          {readiness.data ? (
            <Descriptions
              className="check-list"
              size="small"
              column={1}
              items={Object.entries(readiness.data.checks).map(([name, check]) => ({
                key: name,
                label: name,
                children: (
                  <Tag color={check.status === "ok" ? "success" : "error"}>
                    {check.status === "ok" ? "OK" : check.detail ?? "ERROR"}
                  </Tag>
                ),
              }))}
            />
          ) : null}
        </Card>

        <Card title="本阶段边界" className="status-card">
          <ul className="boundary-list">
            <li>只建立平台机制，不实现登录与业务表。</li>
            <li>OpenAPI 是前后端正式契约。</li>
            <li>数据库迁移可由空库重放。</li>
            <li>错误响应统一携带 request_id。</li>
          </ul>
        </Card>
      </div>
    </Space>
  );
}

function NotFoundPage() {
  return (
    <Card className="not-found">
      <Title level={2}>页面不存在</Title>
      <Paragraph type="secondary">当前路径还没有对应页面。</Paragraph>
      <Link to="/">返回应用首页</Link>
    </Card>
  );
}

export function App() {
  return (
    <Layout className="app-shell">
      <Header className="app-header">
        <Link to="/" className="brand" aria-label="Schorder 首页">
          <span className="brand-mark">S</span>
          <span>Schorder</span>
        </Link>
        <Tag variant="filled" color="gold">
          M0 工程底座
        </Tag>
      </Header>
      <Content className="app-content">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </Content>
      <Footer className="app-footer">Schorder · API-first campus ordering</Footer>
    </Layout>
  );
}
