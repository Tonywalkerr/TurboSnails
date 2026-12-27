data "yandex_compute_image" "ubuntu" {
  family = "ubuntu-2404-lts"
}

resource "yandex_compute_instance" "turbosnails_test_vm" {
  name        = "turbosnails-test-vm"
  platform_id = "standard-v3"

  resources {
    cores  = 2
    memory = 2
  }

  boot_disk {
    initialize_params {
      image_id = data.yandex_compute_image.ubuntu.id
      size     = 20
      type     = "network-hdd"
    }
  }

  network_interface {
    subnet_id          = yandex_vpc_subnet.turbosnails_staging_subnet.id
    nat                = true
    security_group_ids = [yandex_vpc_security_group.turbosnails_sec_group.id]
  }

  metadata = {
    ssh-keys = "ubuntu:${trimspace(var.ssh_public_key)}"
  }
}

output "internal_ip_address" {
  value = yandex_compute_instance.turbosnails_test_vm.network_interface.0.ip_address
}

output "external_ip_address" {
  value = yandex_compute_instance.turbosnails_test_vm.network_interface.0.nat_ip_address
}
