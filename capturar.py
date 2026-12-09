import os, sys, time
import cv2

clube = sys.argv[1]
pasta = sys.argv[2] if len(sys.argv) > 2 else "train"
destino = f"dataset/{pasta}/{clube}"
os.makedirs(destino, exist_ok=True)
n = len(os.listdir(destino))

cam = cv2.VideoCapture(0)
while True:
    ok, frame = cam.read()
    if not ok:
        break
    vis = frame.copy()
    cv2.putText(vis, f"{clube} ({pasta}): {n} fotos | ESPACO=salvar Q=sair",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.imshow("capturar", vis)
    tecla = cv2.waitKey(1) & 0xFF
    if tecla == 32:
        cv2.imwrite(f"{destino}/{time.time_ns()}.jpg", frame)
        n += 1
    elif tecla == ord("q"):
        break
cam.release()
cv2.destroyAllWindows()
