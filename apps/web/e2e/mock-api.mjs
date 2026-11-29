import { createServer } from "node:http"
import { readFile } from "node:fs/promises"

const fixtureDir = new URL("../fixtures/", import.meta.url)
const realFixture = JSON.parse(await readFile(new URL("evidence_real.json", fixtureDir), "utf8"))
const limitedFixture = JSON.parse(await readFile(new URL("evidence_limited.json", fixtureDir), "utf8"))
const conflictFixture = JSON.parse(await readFile(new URL("evidence_conflict.json", fixtureDir), "utf8"))
const snapshotSha256 = "a".repeat(64)
const requests = []

const realEnvelope = {
  ...realFixture,
  cards: [
    ...realFixture.cards,
    {
      review_id: "review-e2e-1",
      claim_id: "capacity",
      excerpt: "Der Koffer passt perfekt ins Handgepäck.",
      source_url: "https://example.com/reviews/e2e-1",
      published_on: "2026-11-01",
      language: "de",
      level: "L1",
      sample_size: 1,
      market: "de",
      source_id: "brand-export",
      authorization: "品牌授权导出",
      authorization_ref: "contract-e2e",
      relevance: "relevant",
      stance: "support",
      stance_votes: { rule: "support", llm: null },
      classification_method: "rule",
      classification_note: "规则命中容量表述。",
      review_required: true,
      review_reasons: ["需要人工复核"],
      is_demo_data: false,
    },
  ],
  l1_notice: null,
  l1_authorization_scope: ["internal_product_validation"],
  l1_snapshot_sha256: snapshotSha256,
}

const server = createServer(async (request, response) => {
  response.setHeader("access-control-allow-origin", "*")
  response.setHeader("access-control-allow-methods", "GET, OPTIONS")
  response.setHeader("access-control-allow-headers", "*")
  if (request.method === "OPTIONS") {
    response.writeHead(204)
    response.end()
    return
  }

  const url = new URL(request.url ?? "/", "http://127.0.0.1:8000")
  if (url.pathname === "/health") {
    response.writeHead(200, { "content-type": "application/json" })
    response.end(JSON.stringify({ status: "ok" }))
    return
  }
  if (url.pathname === "/__requests") {
    response.writeHead(200, { "content-type": "application/json" })
    response.end(JSON.stringify({ requests }))
    return
  }

  let payload
  if (url.pathname === "/api/evidence") {
    requests.push({ path: url.pathname, query: url.searchParams.get("query") ?? "" })
    payload = { ...realEnvelope, query: url.searchParams.get("query") ?? realEnvelope.query }
  } else if (url.pathname === "/api/evidence/demo") {
    const scenario = url.searchParams.get("scenario")
    requests.push({ path: url.pathname, scenario })
    payload = scenario === "conflict" ? conflictFixture : limitedFixture
  } else {
    response.writeHead(404, { "content-type": "application/json" })
    response.end(JSON.stringify({ detail: "Not found" }))
    return
  }

  response.writeHead(200, { "content-type": "application/json" })
  response.end(JSON.stringify(payload))
})

server.listen(8000, "127.0.0.1", () => {
  console.log("Mock API listening on http://127.0.0.1:8000")
})
