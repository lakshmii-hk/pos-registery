-- schema.sql
-- Run this in your Supabase SQL Editor

-- 0. Drop existing tables if they exist from the old prototype to prevent conflicts
DROP TABLE IF EXISTS public.invoice_items CASCADE;
DROP TABLE IF EXISTS public.invoices CASCADE;
DROP TABLE IF EXISTS public.procurement CASCADE;
DROP TABLE IF EXISTS public.suppliers CASCADE;
DROP TABLE IF EXISTS public.products CASCADE;
DROP TABLE IF EXISTS public.users CASCADE;

-- Also drop old function if it exists
DROP FUNCTION IF EXISTS public.reduce_stock CASCADE;
DROP FUNCTION IF EXISTS public.update_product_stock CASCADE;

-- 1. Create a users table linked to Auth
CREATE TABLE public.users (
    id UUID REFERENCES auth.users NOT NULL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    role TEXT CHECK (role IN ('admin', 'staff')) NOT NULL DEFAULT 'staff',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Products table
CREATE TABLE public.products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. Suppliers table
CREATE TABLE public.suppliers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    contact TEXT NOT NULL,
    address TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. Procurement table
CREATE TABLE public.procurement (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    supplier_id UUID REFERENCES public.suppliers(id) ON DELETE CASCADE,
    product_id UUID REFERENCES public.products(id) ON DELETE CASCADE,
    quantity INT NOT NULL,
    date TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 5. Invoices table
CREATE TABLE public.invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    total DECIMAL(10, 2) NOT NULL,
    date TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 6. Invoice_items table
CREATE TABLE public.invoice_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID REFERENCES public.invoices(id) ON DELETE CASCADE,
    product_id UUID REFERENCES public.products(id) ON DELETE CASCADE,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL
);

-- 7. Trigger Function for updating stock
CREATE OR REPLACE FUNCTION update_product_stock()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' AND TG_TABLE_NAME = 'procurement' THEN
        -- Increase stock when procured
        UPDATE public.products SET stock = stock + NEW.quantity WHERE id = NEW.product_id;
    ELSIF TG_OP = 'INSERT' AND TG_TABLE_NAME = 'invoice_items' THEN
        -- Decrease stock when sold (invoiced)
        UPDATE public.products SET stock = stock - NEW.quantity WHERE id = NEW.product_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Procurement trigger
CREATE TRIGGER after_procurement_insert
    AFTER INSERT ON public.procurement
    FOR EACH ROW
    EXECUTE FUNCTION update_product_stock();

-- Invoice Items trigger
CREATE TRIGGER after_invoice_item_insert
    AFTER INSERT ON public.invoice_items
    FOR EACH ROW
    EXECUTE FUNCTION update_product_stock();

-- 8. Allowed Staff
DROP TABLE IF EXISTS public.allowed_staff CASCADE;
CREATE TABLE public.allowed_staff (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
