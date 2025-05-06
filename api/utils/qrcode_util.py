import qrcode

def generate_qrcode(data, path="output/qrcode.png"):
    img = qrcode.make(data)
    img.save(path)
    return path
