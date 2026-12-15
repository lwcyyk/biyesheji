disable_mlock = true
api_addr = "https://bao:8200"
cluster_addr = "https://bao:8201"

storage "raft" {
  path = "/openbao/data"
  node_id = "m606-bao"
}

listener "tcp" {
  address = "0.0.0.0:8200"
  cluster_address = "0.0.0.0:8201"
  tls_cert_file = "/m606-tls/server.crt"
  tls_key_file = "/m606-tls/server.key"
}

audit "file" "file" {
  description = "M6-06 lab audit"
  options = {
    file_path = "/openbao/data/m606-audit.jsonl"
  }
}
