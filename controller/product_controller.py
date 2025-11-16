import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from sqlalchemy.exc import IntegrityError

from model.db import SessionLocal
from model.product import Product
from model.pricing_engine import evaluate_pricing


bp = Blueprint('products', __name__)

# Validación simple de imágenes
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[-1].lower() in ALLOWED_EXTENSIONS


@bp.route('/')
def index():
    session = SessionLocal()
    products = session.query(Product).order_by(Product.id.desc()).all()

    simulate_pf_id = request.args.get('simulate_pf', type=int)
    simulate_all = request.args.get('simulate_all', type=int)

    priced = []
    for p in products:
        simulated = False
        p_eval = p
        if simulate_all:
            simulated = True
            p_eval = Product(
                sku=p.sku,
                name=p.name,
                base_price=p.base_price,
                stock=p.stock,
                margin_percent=p.margin_percent,
                lead_time_days=p.lead_time_days,
                visits_day=p.visits_day,
                sales_day=p.sales_day,
                financing_requested=True,
                free_shipping=p.free_shipping,
                return_restricted=p.return_restricted,
                extended_warranty=p.extended_warranty,
            )
        elif simulate_pf_id and simulate_pf_id == p.id:
            simulated = True
            # Crear un objeto temporal para evaluación sin alterar DB
            p_eval = Product(
                sku=p.sku,
                name=p.name,
                base_price=p.base_price,
                stock=p.stock,
                margin_percent=p.margin_percent,
                lead_time_days=p.lead_time_days,
                visits_day=p.visits_day,
                sales_day=p.sales_day,
                financing_requested=True,
                free_shipping=p.free_shipping,
                return_restricted=p.return_restricted,
                extended_warranty=p.extended_warranty,
            )

        res = evaluate_pricing(p_eval)
        priced.append((p, res, simulated))

    session.close()
    return render_template('index.html', products=priced, simulate_all=bool(simulate_all))


@bp.route('/product/new', methods=['GET', 'POST'])
def product_new():
    session = SessionLocal()
    if request.method == 'POST':
        try:
            data = request.form
            # Manejo de imagen subida
            image_file = request.files.get('image')
            image_url = None
            if image_file and image_file.filename:
                base_name = secure_filename(image_file.filename)
                if not allowed_file(base_name) or not (image_file.mimetype or '').startswith('image/'):
                    flash('Imagen inválida. Usa JPG/PNG/WEBP (máx 5MB).', 'error')
                    session.close()
                    return render_template('product_form.html')
                # Tamaño del archivo
                try:
                    pos = image_file.stream.tell()
                    image_file.stream.seek(0, os.SEEK_END)
                    size = image_file.stream.tell()
                    image_file.stream.seek(pos)
                except Exception:
                    size = None
                if size and size > MAX_IMAGE_SIZE:
                    flash('La imagen supera 5MB. Reduce el tamaño.', 'error')
                    session.close()
                    return render_template('product_form.html')

                os.makedirs(os.path.join('static', 'uploads'), exist_ok=True)
                # Evitar colisiones: prefijo con timestamp
                stamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
                filename = f"{stamp}_{base_name}"
                save_path = os.path.join('static', 'uploads', filename)
                image_file.save(save_path)
                image_url = f"/static/uploads/{filename}"
            p = Product(
                sku=data.get('sku').strip(),
                name=data.get('name').strip(),
                base_price=float(data.get('base_price') or 0),
                stock=int(data.get('stock') or 0),
                margin_percent=float(data.get('margin_percent') or 0),
                lead_time_days=int(data.get('lead_time_days') or 0),
                visits_day=int(data.get('visits_day') or 0),
                sales_day=int(data.get('sales_day') or 0),
                financing_requested=bool(data.get('financing_requested')),
                free_shipping=bool(data.get('free_shipping')),
                return_restricted=bool(data.get('return_restricted')),
                extended_warranty=bool(data.get('extended_warranty')),
                image_url=image_url,
            )
            session.add(p)
            session.commit()
            flash('Producto creado correctamente', 'success')
            return redirect(url_for('products.index'))
        except IntegrityError:
            session.rollback()
            flash('SKU duplicado. Ingrese otro.', 'error')
        except Exception as e:
            session.rollback()
            flash(f'Error: {e}', 'error')
    session.close()
    return render_template('product_form.html', product=None)


@bp.route('/product/<int:id>/edit', methods=['GET', 'POST'])
def product_edit(id: int):
    session = SessionLocal()
    p = session.query(Product).filter_by(id=id).first()
    if not p:
        session.close()
        flash('Producto no encontrado', 'error')
        return redirect(url_for('products.index'))

    if request.method == 'POST':
        try:
            data = request.form
            # Actualizar campos básicos
            p.sku = data.get('sku', p.sku).strip()
            p.name = data.get('name', p.name).strip()
            p.base_price = float(data.get('base_price') or p.base_price or 0)
            p.stock = int(data.get('stock') or p.stock or 0)
            p.margin_percent = float(data.get('margin_percent') or p.margin_percent or 0)
            p.lead_time_days = int(data.get('lead_time_days') or p.lead_time_days or 0)
            p.visits_day = int(data.get('visits_day') or p.visits_day or 0)
            p.sales_day = int(data.get('sales_day') or p.sales_day or 0)
            p.financing_requested = bool(data.get('financing_requested'))
            p.free_shipping = bool(data.get('free_shipping'))
            p.return_restricted = bool(data.get('return_restricted'))
            p.extended_warranty = bool(data.get('extended_warranty'))

            # Manejo de imagen si se sube nueva
            image_file = request.files.get('image')
            if image_file and image_file.filename:
                base_name = secure_filename(image_file.filename)
                if not allowed_file(base_name) or not (image_file.mimetype or '').startswith('image/'):
                    flash('Imagen inválida. Usa JPG/PNG/WEBP (máx 5MB).', 'error')
                    session.close()
                    return render_template('product_form.html', product=p)
                try:
                    pos = image_file.stream.tell()
                    image_file.stream.seek(0, os.SEEK_END)
                    size = image_file.stream.tell()
                    image_file.stream.seek(pos)
                except Exception:
                    size = None
                if size and size > MAX_IMAGE_SIZE:
                    flash('La imagen supera 5MB. Reduce el tamaño.', 'error')
                    session.close()
                    return render_template('product_form.html', product=p)

                os.makedirs(os.path.join('static', 'uploads'), exist_ok=True)
                stamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
                filename = f"{stamp}_{base_name}"
                save_path = os.path.join('static', 'uploads', filename)
                image_file.save(save_path)

                # borrar anterior si era local en uploads
                try:
                    if p.image_url and p.image_url.startswith('/static/uploads/'):
                        old_file = os.path.join('static', 'uploads', os.path.basename(p.image_url))
                        if os.path.exists(old_file):
                            os.remove(old_file)
                except Exception:
                    pass

                p.image_url = f"/static/uploads/{filename}"

            session.commit()
            flash('Producto actualizado correctamente', 'success')
            session.close()
            return redirect(url_for('products.index'))
        except IntegrityError:
            session.rollback()
            flash('SKU duplicado. Ingrese otro.', 'error')
        except Exception as e:
            session.rollback()
            flash(f'Error: {e}', 'error')
    session.close()
    return render_template('product_form.html', product=p)


@bp.route('/product/<int:id>/delete', methods=['POST'])
def product_delete(id: int):
    session = SessionLocal()
    p = session.query(Product).filter_by(id=id).first()
    if not p:
        session.close()
        flash('Producto no encontrado', 'error')
        return redirect(url_for('products.index'))
    try:
        # eliminar archivo si es local
        try:
            if p.image_url and p.image_url.startswith('/static/uploads/'):
                old_file = os.path.join('static', 'uploads', os.path.basename(p.image_url))
                if os.path.exists(old_file):
                    os.remove(old_file)
        except Exception:
            pass
        session.delete(p)
        session.commit()
        flash('Producto eliminado', 'success')
    except Exception as e:
        session.rollback()
        flash(f'Error eliminando: {e}', 'error')
    finally:
        session.close()
    return redirect(url_for('products.index'))