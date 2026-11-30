"""Pretrained English EasyOCR inference. No OCR fine-tuning is performed."""
import argparse
import json
from pathlib import Path


def read_image(image_path, weights=None, max_crops=8):
    import easyocr
    import torch
    import numpy as np
    from PIL import Image, ImageOps
    gpu = torch.cuda.is_available()
    if not gpu: torch.set_num_threads(4)
    image = ImageOps.exif_transpose(Image.open(image_path)).convert('RGB')
    reader = easyocr.Reader(['en'], gpu=gpu)
    def read(patch, offset=(0,0), scale=(1,1)):
        return [{'text':text, 'ocr_score':float(score),
            'box':[[float(x)/scale[0]+offset[0],float(y)/scale[1]+offset[1]] for x,y in box]}
            for box,text,score in reader.readtext(np.array(patch),detail=1,paragraph=False,
                batch_size=8,workers=0,rotation_info=None,canvas_size=1600)]
    full = image.copy(); full.thumbnail((1600,1600))
    result = {'ocr_custom_trained':False, 'ocr_engine':'pretrained EasyOCR English',
        'image_size':list(image.size), 'full_image':read(full,scale=(full.width/image.width,full.height/image.height)),
        'yolo_crops':[], 'detector_used':False}
    if weights:
        from ultralytics import YOLO
        assert Path(weights).is_file(), 'Checkpoint missing'
        model = YOLO(str(weights))
        assert model.names == {0:'ingredient',1:'strength'}, 'Wrong checkpoint classes'
        prediction = model.predict(image,imgsz=960,conf=.25,verbose=False,max_det=max_crops)[0]
        result['detector_used'] = True
        for box in prediction.boxes:
            x1,y1,x2,y2 = box.xyxy[0].tolist(); w=x2-x1;h=y2-y1
            rect=(max(0,int(x1-w*.12)),max(0,int(y1-h*.2)),
                  min(image.width,int(x2+w*.12)+1),min(image.height,int(y2+h*.2)+1))
            if rect[2]<=rect[0] or rect[3]<=rect[1]:continue
            crop=image.crop(rect);factor=min(2.,1200/max(crop.size))
            size=(max(1,round(crop.width*factor)),max(1,round(crop.height*factor)))
            crop=crop.resize(size,Image.Resampling.LANCZOS)
            result['yolo_crops'].append({'detector_class':model.names[int(box.cls[0])],
                'detector_score':float(box.conf[0]),'crop_box':list(rect),
                'lines':read(crop,rect[:2],(size[0]/(rect[2]-rect[0]),size[1]/(rect[3]-rect[1])))})
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image',required=True)
    p.add_argument('--weights',default=None,help='Optional two-class YOLO checkpoint')
    p.add_argument('--output',default='outputs/ocr_result.json')
    args=p.parse_args()
    output=read_image(args.image,args.weights)
    target=Path(args.output);target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding='utf-8')
    print('Saved OCR evidence to',target)


if __name__ == '__main__':main()
