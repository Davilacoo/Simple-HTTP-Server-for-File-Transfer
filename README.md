# Simple HTTP File Transfer Server

This project implements a **simple HTTP file transfer server** using only the Python standard library.  
The goal is to demonstrate core **Computer Networks and HTTP concepts**, focusing on clarity, correctness, and security rather than production-level complexity.

The server allows clients to:
- List available files
- Download files using HTTP GET
- Upload files using HTTP POST (multipart/form-data)
- Check server availability via a health endpoint

---

## Project Overview

The server follows a **classic client–server architecture**:
- A web browser or HTTP client acts as the client
- The Python application acts as the HTTP server
- Communication takes place over TCP using the HTTP protocol

All files are served from a controlled directory (`shared/`), ensuring isolation from the rest of the filesystem.

---

## Features

- HTTP GET for file listing and file download
- HTTP POST for file upload
- Dynamic HTML user interface
- Streaming file transfers (chunk-based)
- Path traversal protection
- Upload size limitation
- Health check endpoint (`/health`)
- Modular and readable code structure

---

## Project Structure

