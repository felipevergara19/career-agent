terraform {
  backend "s3" {
    bucket       = "felipe-terraform-tfstate-228820574031"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
