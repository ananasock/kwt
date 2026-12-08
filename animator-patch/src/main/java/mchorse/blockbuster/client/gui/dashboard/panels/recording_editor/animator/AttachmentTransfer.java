package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.Arrays;
import java.util.List;
import java.util.Objects;
import mchorse.blockbuster.Blockbuster;
import mchorse.blockbuster.network.server.recording.actions.ServerHandlerActionsChange;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import mchorse.mclib.client.gui.framework.GuiBase;
import mchorse.mclib.client.gui.framework.elements.buttons.GuiButtonElement;
import mchorse.mclib.client.gui.framework.elements.context.GuiSimpleContextMenu;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.mclib.client.gui.utils.Icons;
import mchorse.mclib.client.gui.utils.keys.IKey;
import mchorse.metamorph.api.morphs.AbstractMorph;
import mchorse.metamorph.bodypart.BodyPart;
import mchorse.metamorph.bodypart.BodyPartManager;
import mchorse.vanilla_pack.morphs.ItemMorph;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiScreen;
import net.minecraft.client.resources.I18n;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.JsonToNBT;
import net.minecraft.nbt.NBTException;
import net.minecraft.nbt.NBTTagCompound;

public final class AttachmentTransfer {
    private static final String PREFIX="blockbuster.animator.transfer.";
    private static IKey label(String name) { return IKey.lang(PREFIX+name); }
    private static void error(String name) { AnimatorTools.error(I18n.func_135052_a(PREFIX+name)); }

    // Use Metamorph's native body-part clipboard format, including placement and equipment.
    static NBTTagCompound snapshot(BodyPart part) {
        if (part==null || part.morph.get()==null) return null;
        NBTTagCompound tag=new NBTTagCompound();
        part.toNBT(tag);
        return tag.func_74737_b();
    }

    private static BodyPart wrap(AbstractMorph morph) {
        if(morph==null) return null;
        BodyPart part=new BodyPart();
        part.useTarget=morph.useTargetDefault();
        part.morph.setDirect(morph);
        return part;
    }

    static NBTTagCompound readClipboard(String text) {
        if(text==null || text.length()>1048576 || !text.trim().startsWith("{")) return null;
        try {
            NBTTagCompound tag=JsonToNBT.func_180713_a(text);
            // A whole morph may itself have a "Morph" field; its own Name takes precedence.
            if(tag.func_150297_b("Name",8)) {
                NBTTagCompound part=new NBTTagCompound();
                part.func_74782_a("Morph",tag);
                return part;
            }
            if (tag.func_150297_b("Morph",10) && tag.func_74775_l("Morph").func_150297_b("Name",8)) return tag;
        } catch(NBTException ignored) { /* Not a copied morph. */ }
        return null;
    }

    static BodyPart restore(NBTTagCompound data,String limb) {
        if(data==null) return null;
        BodyPart part=new BodyPart();
        try { part.fromNBT(data.func_74737_b()); }
        catch(RuntimeException invalid) { return null; }
        if(part.morph.get()==null) return null;
        part.limb=limb;
        return part;
    }

    static BodyPart held(ItemStack stack,String limb) {
        if(stack==null || stack.func_190926_b()) return null;
        // Light level zero is a vanilla ItemBlock; the other fifteen use ItemBlockModel.
        if(stack.func_77942_o() && Arrays.asList(Blockbuster.modelBlockItems).contains(stack.func_77973_b())) {
            NBTTagCompound tile=stack.func_77978_p().func_74775_l("BlockEntityTag");
            if(tile.func_150297_b("Morph",10)) {
                NBTTagCompound data=new NBTTagCompound();
                data.func_74782_a("Morph",tile.func_74775_l("Morph"));
                BodyPart part=restore(data,limb);
                if(part!=null) part.useTarget=part.morph.get().useTargetDefault();
                return part;
            }
        }
        ItemMorph morph=new ItemMorph();
        morph.setStack(stack.func_77946_l());
        BodyPart part=wrap(morph);
        part.limb=limb;
        return part;
    }

    private static BodyPart selection(GuiAnimatorPanel p) {
        return p.getPart(p.getEditMorph(),p.selectedPart());
    }

    private static AbstractMorph sourceMorph(GuiAnimatorPanel p) {
        Record record=p.panel.record;
        int tick=PoseKeyframes.clampTick(record,p.panel.timeline.getCurrentTick());
        if(tick<0) return null;
        Record.FoundAction found=record.seekMorphAction(tick,null);
        AbstractMorph raw=found==null ? p.getBaseMorph() : found.action.morph;
        // An ItemMorph may have no editable pose or limb list. It is still a valid prop.
        if(raw!=null && !Posers.canPose(raw)) return raw;
        AbstractMorph edited=p.getEditMorph();
        return edited!=null ? edited : raw;
    }

    private static void copy(GuiAnimatorPanel p) {
        BodyPart part=selection(p);
        if(part==null) part=wrap(sourceMorph(p));
        NBTTagCompound tag=snapshot(part);
        if(tag!=null) GuiScreen.func_146275_d(tag.toString());
    }

    private static void attach(GuiAnimatorPanel p,BodyPart part) {
        if(p.isPlaying() || p.panel.record==null) return;
        if(part==null || part.morph.get()==null) { error("invalid"); return; }
        String limb=p.bodyLimb();
        AbstractMorph target=p.getEditMorph();
        IPoser poser=Posers.of(target);
        if(limb==null || poser==null || !poser.limbs(target).contains(limb) || GuiAnimatorPanel.parts(target)==null) {
            error("no_limb"); return;
        }
        NBTTagCompound data=snapshot(part);
        UndoHistory.beginBatch(p);
        try {
            if(!p.beginEdit()) return;
            BodyPartManager manager=GuiAnimatorPanel.parts(p.key.morph());
            if(manager==null) return;
            part.limb=limb;
            manager.parts.add(part);
            part.init();
            final String model=p.key.morph().name;
            int index=manager.parts.size()-1;
            copyToFollowingKeys(p.panel.record,p.key,model,limb,data);
            p.limb=GuiAnimatorPanel.partEntry(index,part);
            p.listed=null;
            p.updateEditor();
            p.onPoseChanged();
            p.flush();
        } finally { UndoHistory.endBatch(p); }
    }

    private static void copyToFollowingKeys(Record r,PoseKeyframes.Key key,String model,String limb,NBTTagCompound data) {
        int at=r.getActionIndex(key.tick,key.action);
        if(at<0) return;
        for(int t=key.tick;t<r.actions.size();t++) {
            List<Action> row=r.actions.get(t);
            if(row==null) continue;
            // A hold and the following transition can start on the same tick.
            for(int i=t==key.tick ? at+1 : 0;i<row.size();i++) {
                Action a=row.get(i);
                if(!(a instanceof MorphAction)) continue;
                AbstractMorph next=((MorphAction)a).morph;
                if(next==null || !Objects.equals(model,next.name)) continue;
                IPoser poser=Posers.of(next);
                BodyPartManager manager=GuiAnimatorPanel.parts(next);
                if(poser==null || manager==null || !poser.limbs(next).contains(limb)) continue;
                BodyPart clone=restore(data,limb);
                if(clone==null) continue;
                manager.parts.add(clone);
                clone.init();
                ServerHandlerActionsChange.editAction(a,r,t,i);
            }
        }
    }

    static boolean compact(GuiAnimatorPanel p) { return p.area.h<210; }

    public static void sizeControls(GuiAnimatorPanel p) {
        if(p.attachBox!=null) p.attachBox.setVisible(!compact(p) && p.limbs.isVisible() && !p.isPlaying()
                && GuiAnimatorPanel.parts(p.getEditMorph())!=null);
    }

    static void addToolsActions(GuiAnimatorPanel p,Minecraft mc,GuiSimpleContextMenu menu) {
        if(!p.limbs.isVisible() || GuiAnimatorPanel.parts(p.getEditMorph())==null) {
            if(sourceMorph(p)!=null) menu.action(Icons.COPY,label("copy_morph"),()->copy(p));
            return;
        }
        if(!compact(p)) return;
        actions(p,mc,menu);
        if(p.selectedPart()>=0) {
            menu.action(Icons.EDIT,IKey.lang("blockbuster.gui.record_editor.animator.edit_attached"),()->p.openPicker(true));
            menu.action(Icons.REMOVE,IKey.lang("blockbuster.gui.record_editor.animator.detach"),p::detachPart);
        }
    }

    private static void actions(GuiAnimatorPanel p,Minecraft mc,GuiSimpleContextMenu menu) {
        menu.action(Icons.ADD,label("choose"),()->p.openPicker(false));
        if(mc.field_71439_g!=null && !mc.field_71439_g.func_184614_ca().func_190926_b()) {
            menu.action(Icons.LIMB,label("hand"),()->attach(p,held(mc.field_71439_g.func_184614_ca(),p.bodyLimb())));
        }
        menu.action(Icons.PASTE,label("paste"),()->{
            NBTTagCompound data=readClipboard(GuiScreen.func_146277_j());
            attach(p,restore(data,p.bodyLimb()));
        });
        if(p.getEditMorph()!=null) menu.action(Icons.COPY,label(p.selectedPart()>=0?"copy_part":"copy_morph"),()->copy(p));
    }

    public static void install(GuiAnimatorPanel p,Minecraft mc) {
        GuiButtonElement attach=new GuiButtonElement(mc,label("attach"),b->{
            GuiContext context=GuiBase.getCurrent();
            if(context==null) return;
            GuiSimpleContextMenu menu=new GuiSimpleContextMenu(mc).shadow();
            actions(p,mc,menu);
            context.setContextMenu(menu);
        });
        p.attachBox.flex().relative(p.interpolation).x(-5).y(1F,5);
        attach.flex().relative(p.attachBox).set(5,0,120,20);
        p.attach.removeFromParent();
        p.attach=attach;
        p.attachBox.add(attach);
    }

    private AttachmentTransfer() {}
}
