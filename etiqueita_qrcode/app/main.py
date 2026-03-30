from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import qrcode
from PIL import Image
import io
import os

app = FastAPI()

@app.get("/qrcode/{numero}")
async def gerar_qrcode(numero: str):
    # Gera o QR Code com alta correção
    qr = qrcode.QRCode(
        version=4,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(numero)
    qr.make(fit=True)

    # Cria imagem base do QR Code
    img_qr = qr.make_image(fill_color="black", back_color="white").convert("RGBA")

    # Caminho do logo PNG
    logo_path = "logo.png"
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(BASE_DIR, "logo.png")    
    if os.path.exists(logo_path):
        logo = Image.open(logo_path).convert("RGBA")

        # Redimensiona proporcionalmente
        basewidth = img_qr.size[0] // 4
        wpercent = basewidth / float(logo.size[0])
        hsize = int(float(logo.size[1]) * wpercent)
        logo = logo.resize((basewidth, hsize), Image.Resampling.LANCZOS)

        # Centraliza o logo
        pos = (
            (img_qr.size[0] - logo.size[0]) // 2,
            (img_qr.size[1] - logo.size[1]) // 2
        )

        # Cola o logo com máscara de transparência
        img_qr.paste(logo, pos, mask=logo)

    # Retorna imagem como PNG
    buffer = io.BytesIO()
    img_qr.save(buffer, format="PNG")
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="image/png")
