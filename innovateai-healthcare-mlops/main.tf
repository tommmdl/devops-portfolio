terraform {
  required_version = ">= 1.5"
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.35"
    }
  }
}

provider "kubernetes" {
  config_path    = pathexpand("~/.kube/config")
  config_context = "kind-health-lab"
}

resource "kubernetes_manifest" "demo" {
  manifest = jsondecode(file("${path.module}/deployment.json"))
}
