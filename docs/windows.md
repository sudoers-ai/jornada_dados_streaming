# Preparando o Windows

> ⬅️ [README principal](../README.md)

A maior parte da turma esta no Windows. O caminho e o **WSL2** (um Ubuntu dentro
do Windows) com o **Docker Desktop**. Faca uma vez; depois e so abrir o Ubuntu.

## Passo 1 — Instalar o WSL2 com Ubuntu

No menu Iniciar, abra o **PowerShell como administrador** e rode:

```powershell
wsl --install -d Ubuntu
```

Reinicie o computador se ele pedir. Na primeira vez, o Ubuntu pede um usuario e
uma senha (anote a senha: o `sudo` pede ela).

## Passo 2 — Instalar o Docker Desktop

Baixe em https://www.docker.com/products/docker-desktop/ e instale. Em
**Settings > Resources > WSL Integration**, ligue a integracao com o Ubuntu. Em
**Settings > Resources**, deixe pelo menos **6 GB** de memoria (o Kafka pesa).

## Passo 3 — Instalar o `make` e o `git`

Abra o **Ubuntu** (menu Iniciar) e rode:

```bash
sudo apt update && sudo apt install -y make git
```

## Passo 4 — Baixar o repositório no lugar certo

**Importante:** trabalhe dentro do sistema de arquivos do Linux (`~/`), não em
`/mnt/c/...` (la o Docker fica lento).

Digite uma linha de cada vez:

```bash
mkdir -p ~/jornada
cd ~/jornada
git clone https://github.com/sudoers-ai/jornada_dados_streaming.git
cd jornada_dados_streaming
make verificar
```

É a mesma pasta do botão **Instalar**, então a Jornada reconhece a cópia. Se ela já estiver aberta, recarregue a página.

## Dicas para o dia a dia no Windows

- Abra sempre o terminal do **Ubuntu**, não o PowerShell, para rodar `make`.
- O Docker Desktop precisa estar aberto antes de `make subir`.
- Para editar os arquivos, use o VS Code com a extensao **WSL** (`code .` dentro
  da pasta abre o editor ja conectado ao Ubuntu).

## Problemas comuns no Windows

| O que aparece | O que fazer |
|---|---|
| `make: command not found` | você esta no PowerShell; abra o **Ubuntu**. Ou rode o Passo 3 |
| `docker: command not found` | o Docker Desktop esta fechado, ou a WSL Integration esta desligada (Passo 2) |
| o Kafka reinicia sozinho | pouca memoria: aumente em Docker Desktop > Settings > Resources |
| tudo muito lento | o repositório esta em `/mnt/c`; mova para `~/jornada` (Passo 4) |
