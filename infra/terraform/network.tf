resource "yandex_vpc_network" "turbosnails_staging_network" {
  name = "turbosnails-staging-network"
}

resource "yandex_vpc_subnet" "turbosnails_staging_subnet" {
  name           = "turbosnails-staging-subnet"
  zone           = var.zone
  network_id     = yandex_vpc_network.turbosnails_staging_network.id
  v4_cidr_blocks = ["192.168.10.0/24"]
}

resource "yandex_vpc_security_group" "turbosnails_sec_group" {
  name       = "turbosnails-security-group"
  network_id = yandex_vpc_network.turbosnails_staging_network.id
  ingress {
    protocol       = "TCP"
    description    = "SSH for Ansible"
    v4_cidr_blocks = ["0.0.0.0/0"]
    port           = 22
  }

  ingress {
    protocol       = "TCP"
    description    = "FastAPI staging"
    v4_cidr_blocks = ["0.0.0.0/0"]
    port           = 8000
  }

  egress {
    protocol       = "ANY"
    description    = "All outbound"
    v4_cidr_blocks = ["0.0.0.0/0"]
  }
}
