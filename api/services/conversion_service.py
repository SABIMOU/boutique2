def convert_file_to_usdz_glb(input_path: str) -> str:
    # ⚠️ Ici tu intégreras plus tard la vraie logique
    output_path = input_path.replace("uploads", "output").replace(".obj", ".glb")
    
    # Simuler une conversion
    with open(input_path, "rb") as f_in, open(output_path, "wb") as f_out:
        f_out.write(f_in.read())

    return output_path
