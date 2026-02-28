import cv2

backends = [('CAP_DSHOW', cv2.CAP_DSHOW), ('CAP_MSMF', cv2.CAP_MSMF), ('CAP_ANY', cv2.CAP_ANY)]
for name, b in backends:
    for i in range(0, 4):
        try:
            cap = cv2.VideoCapture(i, b)
            ok = cap.isOpened()
            ret, frame = (False, None)
            if ok:
                ret, frame = cap.read()
            print(f'Backend={name:8} index={i} opened={ok} read_ret={ret} frame_none={frame is None}')
        except Exception as e:
            print('ERROR', name, i, e)
        finally:
            try:
                cap.release()
            except Exception:
                pass
