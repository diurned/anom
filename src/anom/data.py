#!/usr/bin/env python3
# -*- coding: utf-8 -*-


DEFAULT_MODEL = "fastino/gliner2.5-multi-v1"
DEFAULT_THRESHOLD = 0.35


# NOTE: Each entity has:
#   description: What the model should detect.
#   example:     A representative example of the entity.
#   replacement: Placeholder prefix.
#
# The example is combined with the description and passed to GLiNER2.

DEFAULT_TAXONOMY = {
    "DOMAIN": {
        "description": "Internet domains, internal domains and subdomains",
        "example": "internal.acme.com",
        "replacement": "DOMAIN",
    },
    "IP_ADDRESS": {
        "description": "IPv4 and IPv6 addresses",
        "example": "192.168.1.15",
        "replacement": "IP",
    },
    "URL": {
        "description": "Complete URLs, including paths and query parameters",
        "example": "https://target.com/admin",
        "replacement": "URL",
    },
    "USERNAME": {
        "description": "Usernames, login names and authentication identifiers",
        "example": "administrator",
        "replacement": "USERNAME",
    },
    "PASSWORD": {
        "description": "Passwords and passphrases",
        "example": "SuperSecret123",
        "replacement": "PASSWORD",
    },
    "API_KEY": {
        "description": "API keys, access tokens and application secrets",
        "example": "sk-...",
        "replacement": "SECRET",
    },
    "FILE_PATH": {
        "description": "Filesystem paths and configuration file locations",
        "example": "/var/www/html/config.php",
        "replacement": "FILE_PATH",
    },
    "COMMAND": {
        "description": "Shell commands and executable invocations with arguments",
        "example": "nmap -sV 192.168.1.15",
        "replacement": "COMMAND",
    },
    "HASH": {
        "description": "Cryptographic hashes such as MD5, SHA1, SHA256 and SHA512",
        "example": "SHA256:...",
        "replacement": "HASH",
    },
    "ORGANIZATION": {
        "description": "Company names, customer names and organizations",
        "example": "Acme Corporation",
        "replacement": "ORGANIZATION",
    },
    "PERSON": {
        "description": "Names of real people, including employees and administrators",
        "example": "John Smith",
        "replacement": "PERSON",
    },
    "HOSTNAME": {
        "description": "Computer names, server names and domain controller hostnames",
        "example": "DC01.corp.local",
        "replacement": "HOSTNAME",
    },
    "HTTP_HEADER": {
        "description": "HTTP headers and their values, including authentication headers",
        "example": "Authorization: Bearer token",
        "replacement": "HTTP_HEADER",
    },
    "HTTP_REQUEST": {
        "description": "HTTP requests including methods, paths, headers and bodies",
        "example": "GET /admin HTTP/1.1",
        "replacement": "HTTP_REQUEST",
    },
    "HTTP_RESPONSE": {
        "description": "HTTP responses including status codes, headers and bodies",
        "example": "HTTP/1.1 200 OK",
        "replacement": "HTTP_RESPONSE",
    },
    "DATABASE_NAME": {
        "description": "Database names, schemas and table names",
        "example": "production_users",
        "replacement": "DATABASE_NAME",
    },
    "DATABASE_RECORD": {
        "description": "Database records, rows and sensitive business or personal data",
        "example": "John Smith, john@acme.com, administrator",
        "replacement": "DATABASE_RECORD",
    },
    "EMAIL_ADDRESS": {
        "description": "Email addresses identifying people or organizations",
        "example": "john.smith@acme.com",
        "replacement": "EMAIL",
    },
    "SSH_KEY": {
        "description": "SSH private keys, public keys and SSH authentication material",
        "example": "-----BEGIN OPENSSH PRIVATE KEY-----",
        "replacement": "SSH_KEY",
    },
    "CERTIFICATE": {
        "description": "TLS certificates, certificate contents and fingerprints",
        "example": "-----BEGIN CERTIFICATE-----",
        "replacement": "CERTIFICATE",
    },
    "INTERNAL_SERVICE": {
        "description": "Internal applications, APIs and infrastructure services",
        "example": "internal-auth-service",
        "replacement": "INTERNAL_SERVICE",
    },
    "NETWORK_RANGE": {
        "description": "CIDR network ranges, subnets and internal network prefixes",
        "example": "192.168.1.0/24",
        "replacement": "NETWORK_RANGE",
    },
}
